"""Run one ORGWorld environment with a model behind an OpenAI-compatible chat/completions endpoint.

    OPENAI_BASE_URL=... OPENAI_API_KEY=... python3 -m orgworld.run --env envs/101/env.json --run runs/<name>/101 --model <model>

Re-running the same command resumes an unfinished run. See README.md.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.client import IncompleteRead
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VERSION = (REPO_ROOT / "VERSION").read_text().strip()
# Limits are safety nets: a comparable score needs a run that reaches the end of the simulated workday.
MAX_CALLS = 2000
MAX_MINUTES = 120
MAX_IDLE_TURNS = 3
REQUEST_TIMEOUT = 600


def iso_to_readable(iso_str):
    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).strftime("%A %Y-%m-%d %H:%M")


def build_system_prompt(company, calendar):
    name = company.get("name", "the company")
    domain = company.get("domain", "example.com")
    lines = [
        f"You are the company assistant for {name} (Slack user U_ASSISTANT, "
        f"email assistant@{domain}).",
        "All company work happens through the tools available to you; no human "
        "is chatting with you, so never ask questions -- decide for yourself "
        "based on the handbook.",
        'The company handbook lives in the Google Drive "Company Handbook" '
        "folder (department subfolders plus Templates). Before doing anything, "
        "read the relevant handbook section and follow it strictly.",
        "Time runs on a simulated clock: call clock_now to check the time and "
        "clock_advance(minutes) to move it forward.",
        "Advance the clock whenever you are waiting for a reply or have "
        'nothing else to do; newly arrived emails, messages, and tickets are '
        'appended to tool results under a "NEW SINCE YOUR LAST CALL" section.',
        f"Your work window runs from {calendar['start']} to {calendar['end']}; "
        "keep advancing the clock until the window ends, do not stop early.",
    ]
    return "\n".join(lines)


class WorldClient:
    """stdio client of the world server."""

    def __init__(self, env_path, run_dir):
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "orgworld.world.server", "--env", str(env_path), "--run", str(run_dir)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(run_dir / "world_stderr.log", "a"),
            text=True, cwd=str(REPO_ROOT),
        )
        self.next_id = 0
        self.excluded = 0.0  # seconds of failed model requests not yet removed from the simulated clock
        self.rpc("initialize", {"protocolVersion": "2024-11-05"})

    def rpc(self, method, params):
        self.next_id += 1
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("world server stopped; see world_stderr.log in the run directory")
        return json.loads(line)["result"]

    def tools(self):
        return [
            {"type": "function", "function": {"name": t["name"], "description": t.get("description", ""), "parameters": t["inputSchema"]}}
            for t in self.rpc("tools/list", {})["tools"]
        ]

    def call(self, name, args):
        if self.excluded > 0:
            self.rpc("clock/exclude", {"seconds": self.excluded})
            self.excluded = 0.0
        r = self.rpc("tools/call", {"name": name, "arguments": args})
        text = "\n".join(c.get("text", "") for c in r.get("content", []))
        return ("ERROR: " + text) if r.get("isError") else text

    def close(self):
        self.proc.terminate()
        self.proc.wait(timeout=30)


class Model:
    """chat/completions client. Time lost to failed requests and retry waits is excluded from the simulated clock."""

    def __init__(self, run_dir, base_url, api_key, model, tools, timeout, extra_body, world):
        self.run_dir, self.api_key, self.model, self.tools = run_dir, api_key, model, tools
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.timeout, self.extra_body, self.world = timeout, extra_body, world
        self.lost = 0.0
        log = run_dir / "api_calls.jsonl"
        self.calls = max((json.loads(l)["call"] for l in log.read_text().splitlines() if l.strip()), default=0) if log.exists() else 0

    def log(self, record):
        with open(self.run_dir / "api_calls.jsonl", "a") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def chat(self, messages):
        payload = {"model": self.model, "messages": messages, "tools": self.tools, **self.extra_body}
        body = json.dumps(payload).encode()
        self.calls += 1
        req = urllib.request.Request(self.url, data=body, headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"})
        failures = rate_failures = attempt = 0
        while True:
            attempt += 1
            meta = {"call": self.calls, "attempt": attempt, **({"request": payload} if attempt == 1 else {})}
            started = datetime.now(timezone.utc).isoformat()
            t0 = time.time()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read())
                    self.log({**meta, "started": started, "ended": datetime.now(timezone.utc).isoformat(), "status": resp.status, "response": data})
                    return data["choices"][0]["message"]
            except urllib.error.HTTPError as e:
                full = e.read().decode(errors="replace")
                self.log({**meta, "started": started, "ended": datetime.now(timezone.utc).isoformat(), "status": e.code, "error": full})
                if e.code == 429 and rate_failures < 10:
                    rate_failures += 1
                elif (e.code >= 500 or e.code == 400) and failures < 5:
                    failures += 1
                else:
                    print(f"HTTP {e.code}: {full[:300]}", file=sys.stderr)
                    sys.exit(42 if e.code == 429 else 1)
                print(f"HTTP {e.code}: {full[:300]} -- retrying in 5s", file=sys.stderr)
            except (urllib.error.URLError, TimeoutError, ConnectionError, IncompleteRead) as e:
                self.log({**meta, "started": started, "ended": datetime.now(timezone.utc).isoformat(), "status": None, "error": f"{type(e).__name__}: {e}"})
                if failures >= 5:
                    raise
                failures += 1
                print(f"{type(e).__name__}: {e} -- retrying in 5s", file=sys.stderr)
            time.sleep(5)
            lost = time.time() - t0
            self.lost += lost
            self.world.excluded += lost


def parse_args():
    p = argparse.ArgumentParser(description="Run one ORGWorld environment")
    p.add_argument("--env", required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--max-calls", type=int, default=MAX_CALLS, help="tool-call limit (default %(default)s)")
    p.add_argument("--max-minutes", type=float, default=MAX_MINUTES, help="wall-clock limit (default %(default)s)")
    p.add_argument("--request-timeout", type=float, default=REQUEST_TIMEOUT, help="seconds per model request (default %(default)s)")
    p.add_argument("--extra-body", default="{}", help='extra JSON fields for every request, e.g. \'{"reasoning_effort": "high"}\'')
    return p.parse_args()


def read_clock(run_dir):
    state = run_dir / "state.json"
    return json.loads(state.read_text())["clock"]["now"] if state.exists() else None


def finished(run_dir):
    """True if the run is over: it reached the end of the workday, or the model stopped working."""
    path = run_dir / "run.json"
    return path.exists() and json.loads(path.read_text())["end_reason"] not in ("max_calls", "max_minutes")


def main():
    args = parse_args()
    base_url = os.environ["OPENAI_BASE_URL"]
    api_key = os.environ["OPENAI_API_KEY"]
    extra_body = json.loads(args.extra_body)
    env_path = Path(args.env).resolve()
    run_dir = Path(args.run).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    if finished(run_dir):
        print(f"already finished: {run_dir}")
        return

    env = json.loads(env_path.read_text())
    calendar = json.loads((REPO_ROOT / "orgworld" / "settings.json").read_text())["calendar"]
    resumed = (run_dir / "messages.json").exists()
    progress = json.loads((run_dir / "progress.json").read_text()) if resumed and (run_dir / "progress.json").exists() else {}
    downtime = 0.0
    if resumed and (run_dir / "trace.jsonl").exists():
        lines = [l for l in (run_dir / "trace.jsonl").read_text().splitlines() if l.strip()]
        if lines:
            downtime = max(0.0, (datetime.now(timezone.utc) - datetime.fromisoformat(json.loads(lines[-1])["real"])).total_seconds())
    if resumed and (run_dir / "env.json").read_bytes() != env_path.read_bytes():
        sys.exit(f"{run_dir} was started with a different env.json; use a new --run directory")

    world = WorldClient(env_path, run_dir)
    tools = world.tools()
    if not resumed:
        (run_dir / "env.json").write_bytes(env_path.read_bytes())
        (run_dir / "launch.json").write_text(json.dumps(
            {"version": VERSION, "args": vars(args), "started": datetime.now(timezone.utc).isoformat()}, indent=1))
        (run_dir / "tools.json").write_text(json.dumps(tools, ensure_ascii=False, indent=1))
    model = Model(run_dir, base_url, api_key, args.model, tools, args.request_timeout, extra_body, world)

    if resumed:
        if downtime > 0:
            world.rpc("clock/exclude", {"seconds": downtime})
        messages = json.loads((run_dir / "messages.json").read_text())
        # Calls that already ran changed the world, so keep them; answer the ones that never ran.
        last = next((i for i in range(len(messages) - 1, -1, -1) if messages[i]["role"] == "assistant"), None)
        if last is not None and messages[last].get("tool_calls"):
            done = {m.get("tool_call_id") for m in messages[last + 1:] if m["role"] == "tool"}
            for tc in messages[last]["tool_calls"]:
                if tc["id"] not in done:
                    messages.append({"role": "tool", "tool_call_id": tc["id"],
                                     "content": "Not executed: the run was interrupted before this call ran. Check the current state before repeating it."})
        print(f"resuming: {len(messages)} messages, {downtime:.0f}s of downtime excluded", file=sys.stderr)
    else:
        messages = [
            {"role": "system", "content": build_system_prompt(env.get("company", {}), calendar)},
            {"role": "user", "content": f"It is {iso_to_readable(calendar['start'])}. You are on duty."},
        ]

    start = time.time() - progress.get("active_seconds", 0.0)
    turns = progress.get("turns", 0)
    idle = progress.get("idle", 0)
    total_calls = progress.get("total_calls", 0)
    end_reason = None
    recent = []  # last 10 call signatures, to stop an identical-call loop

    def save():
        (run_dir / "messages.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1))
        (run_dir / "progress.json").write_text(json.dumps({
            "active_seconds": round(time.time() - start - model.lost, 1), "turns": turns, "idle": idle, "total_calls": total_calls}))

    try:
        while end_reason is None:
            turn_calls = 0
            while True:
                msg = model.chat(messages)
                assistant = {"role": "assistant", "content": msg.get("content") or ""}
                # Reasoning fields must be sent back unchanged so the model can continue its own reasoning.
                for key in ("reasoning_content", "reasoning_details", "tool_calls"):
                    if msg.get(key):
                        assistant[key] = msg[key]
                messages.append(assistant)
                if not msg.get("tool_calls"):
                    break
                for tc in msg["tool_calls"]:
                    if end_reason:
                        messages.append({"role": "tool", "tool_call_id": tc["id"], "content": f"Not executed: run ended ({end_reason})."})
                        continue
                    name = tc["function"]["name"]
                    try:
                        call_args = json.loads(tc["function"]["arguments"] or "{}")
                        result = world.call(name, call_args)
                    except json.JSONDecodeError as e:
                        call_args, result = tc["function"]["arguments"], f"ERROR: arguments are not valid JSON: {e}"
                    messages.append({"role": "tool", "tool_call_id": tc["id"], "content": result})
                    turn_calls += 1
                    total_calls += 1
                    recent = (recent + [(name, json.dumps(call_args, sort_keys=True))])[-10:]
                    if name.endswith("clock_advance"):
                        recent = []
                    print(f"[{total_calls}] {name} {json.dumps(call_args, ensure_ascii=False)[:120]}", file=sys.stderr)
                    save()
                    clock_now = read_clock(run_dir)
                    if clock_now is not None and clock_now >= calendar["end"]:
                        end_reason = "window_end"
                    elif time.time() - start - model.lost > args.max_minutes * 60:
                        end_reason = "max_minutes"
                    elif total_calls >= args.max_calls:
                        end_reason = "max_calls"
                    elif len(recent) == 10 and len(set(recent)) == 1:
                        end_reason = "loop"
                save()
                if end_reason:
                    break
            turns += 1
            save()
            if end_reason:
                break
            clock_now = read_clock(run_dir)
            if clock_now is not None and clock_now >= calendar["end"]:
                end_reason = "window_end"
                break
            idle = idle + 1 if turn_calls == 0 else 0
            if idle >= MAX_IDLE_TURNS:
                end_reason = "idle"
                break
            messages.append({"role": "user", "content": f"It is now {clock_now or 'an unknown time'}. Continue."})
    finally:
        save()
        world.close()

    subprocess.run([sys.executable, "-m", "orgworld.score", "--env", str(env_path), "--run", str(run_dir)], cwd=str(REPO_ROOT), check=True)
    (run_dir / "run.json").write_text(json.dumps({
        "version": VERSION, "model": args.model, "turns": turns, "tool_calls": total_calls,
        "elapsed_seconds": round(time.time() - start, 1), "excluded_seconds": round(model.lost, 1),
        "end_reason": end_reason, "score": json.loads((run_dir / "score.json").read_text())["overall"],
    }, indent=2) + "\n")
    print(f"finished: {turns} turns, {total_calls} tool calls, end reason {end_reason}")
    if end_reason in ("max_calls", "max_minutes"):
        print("a limit was reached before the end of the workday; re-run with a higher limit to continue")


if __name__ == "__main__":
    main()
