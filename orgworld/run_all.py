"""Run all environments (or a selection) with one model, several at a time.

    python3 -m orgworld.run_all --model <model> --out runs/<name> [--parallel 4] [--envs 101,102,110-115]

Finished environments are skipped, so re-running the same command resumes. Extra options after
the ones above are passed to orgworld.run.
"""

import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from orgworld.run import REPO_ROOT, finished


def parse_envs(spec):
    if not spec:
        return sorted(p.parent.name for p in (REPO_ROOT / "envs").glob("*/env.json"))
    out = []
    for part in spec.split(","):
        first, _, last = part.partition("-")
        out += [str(i) for i in range(int(first), int(last or first) + 1)]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--envs", default="", help="default: all")
    args, extra = p.parse_known_args()
    out = Path(args.out).resolve()

    def one(env):
        run_dir = out / env
        run_dir.mkdir(parents=True, exist_ok=True)
        if finished(run_dir):
            return env, 0
        with open(run_dir / "harness.log", "a") as log:
            code = subprocess.run(
                [sys.executable, "-m", "orgworld.run", "--env", str(REPO_ROOT / "envs" / env / "env.json"),
                 "--run", str(run_dir), "--model", args.model, *extra],
                cwd=str(REPO_ROOT), stdout=log, stderr=log).returncode
        print(f"{env}: {'done' if code == 0 else f'failed (exit {code}), see {run_dir}/harness.log'}", flush=True)
        return env, code

    with ThreadPoolExecutor(args.parallel) as pool:
        results = list(pool.map(one, parse_envs(args.envs)))
    failed = [env for env, code in results if code]
    print(f"{len(results) - len(failed)}/{len(results)} environments completed"
          + (f"; failed: {','.join(failed)} (re-run the same command to resume)" if failed else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
