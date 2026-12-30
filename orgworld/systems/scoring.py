# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.
import sys

from orgworld.systems.registry import AssertionRegistry


def _check(world, a):
    try:
        return bool(AssertionRegistry.check(world, a))
    except Exception as e:
        print(f"[score] check raised an error, counted as failed: {a.get('type')}: {type(e).__name__}: {e}", file=sys.stderr)
        return False


def score(initial_world, final_world, assertions):
    passed = total = 0
    results = []
    for a in assertions:
        result = _check(final_world, a)
        if _check(initial_world, a):
            if not result:
                total += 1; results.append({"type": a["type"], "passed": False, "excluded": False})
            else:
                results.append({"type": a["type"], "passed": True, "excluded": True})
        else:
            total += 1; passed += int(result)
            results.append({"type": a["type"], "passed": result, "excluded": False})
    return {"passed_all": total > 0 and passed == total, "results": results}
