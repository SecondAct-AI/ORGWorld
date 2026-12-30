from __future__ import annotations

import argparse
import datetime as _dt
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

import orgworld.systems.load
from orgworld.systems import _rng
from orgworld.systems.registry import AssertionRegistry, assertion_key, assertion_nodes
from orgworld.systems.world import World

from orgworld.world.clock import Clock
from orgworld.world.events import EventQueue
from orgworld.world.project import ProjectEngine
from orgworld.world.tools import check_required, load_tool_table


def _log(*a) -> None:
    print(*a, file=sys.stderr, flush=True)


def _semantic_error(text: str) -> bool:
    head = (text or "").lstrip()
    if not head.startswith("{"):
        return False
    try:
        obj = json.loads(head.split("\n\n---")[0])
    except (ValueError, TypeError):
        return False
    if not isinstance(obj, dict):
        return False
    return bool(obj.get("error")) or obj.get("success") is False


class WorldServer:
    def __init__(self, env_path: str, run_dir: str):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.state_path = self.run_dir / "state.json"
        self.trace_path = self.run_dir / "trace.jsonl"
        self.satisfied_path = self.run_dir / "satisfied.json"

        self.env = json.load(open(env_path))
        settings = json.load(open(REPO_ROOT / "orgworld" / "settings.json"))
        self.calendar = settings["calendar"]
        self.company_domain = (self.env.get("company") or {}).get("domain", "example.com")
        self.people = self.env.get("people") or []

        saved = json.loads(self.state_path.read_text()) if self.state_path.exists() else None

        if saved and "world" in saved:
            self.world = World.model_validate(saved["world"])
        else:
            _rng.reseed("load")
            self.world = orgworld.systems.load.load_env(self.env)
            (self.run_dir / "initial_world.json").write_text(json.dumps(self.world.model_dump(mode="json"), ensure_ascii=False))

        self.clock = Clock(self.calendar["start"], saved.get("clock") if saved else None)
        self.queue = EventQueue(self.env, self.calendar, self.people, self.company_domain, saved=saved)
        self.project_engine = ProjectEngine(self.people)
        self.pending_push = list(saved.get("pending_push", [])) if saved else []

        if self.satisfied_path.exists():
            self.satisfied = json.loads(self.satisfied_path.read_text())
        else:
            self.satisfied = (saved or {}).get("satisfied", {})

        self.tool_table = load_tool_table()
        self.n_calls = sum(1 for l in self.trace_path.read_text().splitlines() if l.strip()) if self.trace_path.exists() else 0


    def tools_list(self) -> list[dict]:
        tools = []
        for name, spec in self.tool_table.items():
            tools.append(
                {"name": name, "description": spec["description"], "inputSchema": spec["inputSchema"]}
            )
        tools.append(
            {
                "name": "clock_now",
                "description": "Return the current simulated time.",
                "inputSchema": {"type": "object", "properties": {}},
            }
        )
        tools.append(
            {
                "name": "clock_advance",
                "description": "Move the simulated clock forward by minutes. If an event is due within that span, stop at the earliest one and return.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"minutes": {"type": "integer"}},
                    "required": ["minutes"],
                },
            }
        )
        return tools


    def _sync_and_deliver(self) -> str:
        now_iso = self.clock.now()
        self.world.meta.current_time = now_iso
        self.queue.deliver_due(self.world, now_iso, self.pending_push)
        return now_iso

    def _check_satisfied(self, now_iso: str) -> None:
        for t in self.env.get("threads") or []:
            tid = t["id"]
            bucket = self.satisfied.setdefault(tid, {})
            for a in assertion_nodes([a for a in t.get("assertions") or [] if not a.get("penalty")]):
                if a.get("penalty"):
                    continue
                key = assertion_key(a)
                if key in bucket:
                    continue
                try:
                    ok = AssertionRegistry.check(self.world, a)
                except Exception:
                    ok = False
                if ok:
                    bucket[key] = now_iso

    def _digest(self) -> str:
        if not self.pending_push:
            return ""
        now_iso = self.world.meta.current_time
        lines = [f"--- NEW SINCE YOUR LAST CALL (clock {now_iso}) ---"] + self.pending_push
        self.pending_push = []
        return "\n".join(lines)

    def _persist(self) -> None:
        state = {
            "world": self.world.model_dump(mode="json"),
            "clock": self.clock.to_state(),
            "pending_push": self.pending_push,
            "satisfied": self.satisfied,
            **self.queue.to_state(),
        }
        self.state_path.write_text(json.dumps(state, ensure_ascii=False))
        self.satisfied_path.write_text(json.dumps(self.satisfied, ensure_ascii=False, indent=2))

    def call_tool(self, name: str, args: dict) -> dict:
        args = dict(args or {})
        self.n_calls += 1
        _rng.reseed(f"call-{self.n_calls}")
        self._sync_and_deliver()

        is_error = False
        try:
            if name == "clock_now":
                text = json.dumps({"now": self.clock.now()})
            elif name == "clock_advance":
                minutes = args.get("minutes")
                if not isinstance(minutes, (int, float)) or minutes <= 0:
                    raise ValueError("minutes must be > 0")
                result = self.clock.advance(int(minutes), self.queue.earliest_pending())
                text = json.dumps(result)
            elif name in self.tool_table:
                check_required(self.tool_table[name].get("required"), args)
                fn = self.tool_table[name]["fn"]
                raw = fn(self.world, **args)
                text = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False, default=str)
            else:
                raise ValueError(f"Unknown tool: {name}")
        except Exception as e:
            text = f"{type(e).__name__}: {e}"
            is_error = True

        now_iso = self._sync_and_deliver()

        if not is_error and name == "slack_send_channel_message":
            self.queue.check_colleague_triggers(self.world, args, now_iso)
        if not is_error:
            self.queue.check_output_triggers(self.world, name, args, now_iso, text)
            self.queue.check_state_triggers(self.world, now_iso)
            self.project_engine.after_tool_call(self.world, self.queue, name, args, now_iso)

        self._check_satisfied(now_iso)
        digest = self._digest()
        if digest:
            text = f"{text}\n\n{digest}" if text else digest

        self._persist()

        trace = {
            "clock": now_iso,
            "real": _dt.datetime.now(_dt.timezone.utc).isoformat(),
            "tool": name,
            "args": args,
            "result_head": text[:300],
            "is_error": is_error,
            "semantic_error": (not is_error) and _semantic_error(text),
        }
        with open(self.trace_path, "a") as f:
            f.write(json.dumps(trace, ensure_ascii=False) + "\n")

        return {"content": [{"type": "text", "text": text}], "isError": is_error}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True)
    ap.add_argument("--run", required=True)
    args = ap.parse_args()

    server = WorldServer(args.env, args.run)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        method = req.get("method")
        req_id = req.get("id")

        if method == "notifications/initialized":
            continue

        if method == "initialize":
            params = req.get("params") or {}
            result = {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "world", "version": "0.1"},
            }
            resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
        elif method == "ping":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {}}
        elif method == "clock/exclude":
            seconds = float((req.get("params") or {}).get("seconds", 0))
            server.clock.exclude(seconds)
            server._persist()
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"now": server.clock.now(), "excluded": seconds}}
        elif method == "clock/set":
            params = req.get("params") or {}
            from orgworld.world.clock import parse_iso as _p
            target = _p(params["to"]).timestamp() + float(params.get("offset", 0.0))
            import datetime as _d
            server.clock.frozen_real = _d.datetime.now(_d.timezone.utc) if params.get("freeze") else None
            server.clock.advanced_seconds += target - server.clock.now_dt().timestamp()
            server._persist()
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"now": server.clock.now()}}
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": server.tools_list()}}
        elif method == "tools/call":
            params = req.get("params") or {}
            result = server.call_tool(params.get("name"), params.get("arguments") or {})
            resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
        else:
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }

        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
