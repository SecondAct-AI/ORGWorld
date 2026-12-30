import argparse
import json
import os
import re
import sys


from orgworld.systems.load import load_env
from orgworld.systems.world import World
from orgworld.systems import scoring
from orgworld.systems.registry import assertion_key, assertion_nodes, resolve_cell_refs
from orgworld.systems._utils import loose_equal
from orgworld.world.clock import parse_iso as parse_dt

ROW_IDENTITY_COLUMNS = {
    "name", "account", "customer", "vendor", "legal name", "vendor name", "employee", "person", "cardholder",
    "email", "invoice", "reference", "claim", "ticket", "trip", "campaign", "event", "item", "title", "case",
    "po", "po number", "deal id", "serial number", "asset tag", "tag", "organization", "partner", "referred",
    "requester", "course", "role", "contract", "policy", "product", "question", "keyword", "sender", "number",
    "phrase", "level", "outlet", "deal ids", "remittance email", "contact email", "billing contact",
}

AFTER_SUPPORTED = {"slack_thread_reply", "zd_reply_contains", "slack_message", "email_sent", "email_reply_sent"}



def record_key(rec):
    if "row_id" in rec and "worksheet_id" in rec:
        return f"row::{rec['worksheet_id']}::{rec['row_id']}"
    if rec.get("id") in (None, "") and "ts" in rec:
        return f"ts::{rec['ts']}"
    return rec.get("id")


def collect_records(sys_dump):
    out = {}
    if not isinstance(sys_dump, dict):
        return out
    for coll, items in sys_dump.items():
        if isinstance(items, list):
            for item in items:
                if not isinstance(item, dict):
                    continue
                key = record_key(item)
                if key not in (None, ""):
                    out[key] = (coll, item)
    return out


def diff_system(sys_name, initial_sys, final_sys):
    init_records = collect_records(initial_sys)
    final_records = collect_records(final_sys)
    changes = []

    def display_id(rid, rec):
        return rec.get("id") if rec.get("id") not in (None, "") else rid

    for rid, (coll, rec) in final_records.items():
        if rid not in init_records:
            changes.append({"system": sys_name, "collection": coll, "id": display_id(rid, rec),
                             "change": "added", "record": rec})
        else:
            _, old_rec = init_records[rid]
            if old_rec != rec:
                fields = sorted(k for k in set(old_rec) | set(rec) if old_rec.get(k) != rec.get(k) and k != "id")
                if fields:
                    changes.append({"system": sys_name, "collection": coll, "id": display_id(rid, rec),
                                     "change": "changed", "fields": fields, "record": rec, "old_record": old_rec})
    for rid, (coll, rec) in init_records.items():
        if rid not in final_records:
            changes.append({"system": sys_name, "collection": coll, "id": display_id(rid, rec),
                             "change": "deleted", "record": rec})
    return changes


_NOT_IDENTITY = {"currency_name", "stage_name", "from_name", "first_name", "last_name"}


def identity_strings(rec):
    if isinstance(rec.get("cells"), dict):
        return set()
    ids = set()
    for k, v in rec.items():
        kl = k.lower()
        if not isinstance(v, str) or not v or kl in _NOT_IDENTITY:
            continue
        if kl == "id" or kl.endswith("name") or kl == "email" or kl.endswith("number"):
            ids.add(v)
    if rec.get("first_name") and rec.get("last_name"):
        ids.add(f"{rec['first_name']} {rec['last_name']}")
    return ids


COMM_SYSTEMS = {"gmail", "slack", "asana"}


def delivered_by_world(env):
    rows, orgs, emails = [], set(), set()
    for e in env.get("events", []):
        if e.get("system") == "google_sheets":
            rows.extend(dict(r) for r in e.get("rows", []))
        elif e.get("system") == "zendesk":
            t = e.get("ticket") or {}
            if t.get("organization"):
                orgs.add(str(t["organization"]).strip().lower())
            if t.get("requester"):
                emails.add(str(t["requester"]).strip().lower())
    return rows, orgs, emails


def is_world_delivery(c, delivered):
    rows, orgs, emails = delivered
    if c["change"] != "added":
        return False
    sys_name, coll, rec = c["system"], c["collection"], c["record"]
    if sys_name == "zendesk":
        if coll == "tickets":
            return True
        if coll == "organizations":
            return str(rec.get("name", "")).strip().lower() in orgs
        if coll == "users":
            return str(rec.get("email", "")).strip().lower() in emails
    if sys_name == "google_sheets" and coll == "rows":
        cells = rec.get("cells") or {}
        return any(all(str(cells.get(k, "")) == str(v) for k, v in r.items()) for r in rows)
    return False


def counts_as_change(c, delivered):
    if is_world_delivery(c, delivered):
        return False
    if c["change"] == "added" and c["system"] in COMM_SYSTEMS:
        return False
    fields = set(c.get("fields", []))
    if c["system"] == "gmail" and c["change"] == "changed" and fields <= {"label_ids"}:
        return False
    if c["system"] == "slack" and c["change"] == "changed" and fields <= {"reply_count"}:
        return False
    if (c["system"] == "zendesk" and c.get("collection") == "tickets" and c["change"] == "changed"
            and fields <= {"comments", "first_response_at", "updated_at", "tags", "priority", "group_id"}):
        return False
    if c["system"] == "asana" and c["change"] == "changed" and fields <= {"comments", "modified_at"}:
        return False
    if (c["system"] == "salesforce" and c.get("collection") == "accounts" and c["change"] == "changed"
            and fields <= {"open_tickets", "last_ticket_date", "last_modified_date"}):
        return False
    return True


def env_level_check(initial_world, final_world, env, reference_threads=None):
    reference_threads = reference_threads or env["threads"]
    initial_dump = initial_world.model_dump(mode="json")
    final_dump = final_world.model_dump(mode="json")
    haystack = json.dumps([a for t in reference_threads for a in t["assertions"]], ensure_ascii=False)
    delivered = delivered_by_world(env)

    all_changes = []
    for sys_name in initial_dump:
        if sys_name == "meta":
            continue
        all_changes.extend(diff_system(sys_name, initial_dump.get(sys_name), final_dump.get(sys_name)))

    final_index = {sys_name: collect_records(final_dump.get(sys_name)) for sys_name in final_dump if sys_name != "meta"}

    thread_ids = [t["id"] for t in env["threads"]]
    coord_id = next((t for t in thread_ids if t.startswith("p")), None)
    daily_id = next((t for t in thread_ids if not t.startswith("p")), coord_id)
    coord_idents = set()
    for system in env.get("world", {}).values():
        for records in (system.values() if isinstance(system, dict) else []):
            for r in records if isinstance(records, list) else []:
                if isinstance(r, dict) and str(r.get("thread", "")).startswith("p"):
                    coord_idents |= {str(v) for k, v in r.items()
                                     if isinstance(v, str) and v and (k.lower() in ("id", "email") or k.lower().endswith("name"))}

    def referenced(strings):
        return any(i in haystack for i in strings if i)

    sheet_titles = {}
    for dump in (initial_dump, final_dump):
        for w in (dump.get("google_sheets") or {}).get("worksheets") or []:
            sheet_titles[w["id"]] = str(w.get("title") or "").strip().lower()
    locators = []

    def collect_locators(a):
        if isinstance(a, dict):
            if a.get("sheet") and str(a.get("type", "")).startswith("sheet_"):
                where = a.get("where") or a.get("cells") or {}
                locators.append((str(a["sheet"]).strip().lower(), resolve_cell_refs(final_world, where)))
            for v in a.values():
                collect_locators(v)
        elif isinstance(a, list):
            for v in a:
                collect_locators(v)

    collect_locators([t["assertions"] for t in reference_threads])

    def cells_match(cells, where):
        low = {str(k).strip().lower(): v for k, v in (cells or {}).items()}
        return all(loose_equal(low.get(str(k).strip().lower()), v) for k, v in where.items())

    def identity_cells(cells):
        return {str(v).strip() for k, v in (cells or {}).items()
                if str(k).strip().lower() in ROW_IDENTITY_COLUMNS and isinstance(v, str) and v.strip()}

    def located(sheet, cells):
        if not cells:
            return False
        if any(sh == sheet and where and cells_match(cells, where) for sh, where in locators):
            return True
        return any(i in haystack for i in identity_cells(cells))

    def row_located(c):
        sheet = sheet_titles.get(c["record"].get("worksheet_id"))
        if c["change"] == "added":
            return located(sheet, c["record"].get("cells"))
        if c["change"] == "deleted":
            return located(sheet, c["record"].get("cells"))
        before = (c.get("old_record") or {}).get("cells") or {}
        after = c["record"].get("cells") or {}
        if identity_cells(before) <= identity_cells(after):
            return located(sheet, before) or located(sheet, after)
        return located(sheet, before) and (not identity_cells(after) and not any(after.values()) or located(sheet, after))

    def linked_records(sys_name, rec):
        index = final_index.get(sys_name) or {}
        out = []
        for k, v in rec.items():
            if k.lower() == "id" or not k.lower().endswith("id") or not isinstance(v, str) or not v:
                continue
            hit = index.get(v)
            if hit is not None and hit[1] is not rec:
                out.append(hit[1])
        return out

    hot_emails = {str(r["cells"].get("Email", "")).strip().lower()
                  for r in (initial_dump.get("google_sheets") or {}).get("rows") or []
                  if sheet_titles.get(r.get("worksheet_id")) == "registrations" and str(r["cells"].get("Hot", "")).lower() == "yes"}

    def budget_spent(c):
        if c["system"] != "google_sheets" or c["change"] != "changed":
            return False
        if sheet_titles.get(c["record"].get("worksheet_id")) != "budgets":
            return False
        before, after = (c.get("old_record") or {}).get("cells") or {}, c["record"].get("cells") or {}
        diff = {k for k in set(before) | set(after) if before.get(k) != after.get(k)}
        try:
            return diff == {"Remaining"} and float(after["Remaining"]) < float(before["Remaining"])
        except (TypeError, ValueError):
            return False

    may_add = [m for t in reference_threads for m in t.get("may_add", [])]

    def allowed_row(c):
        if c["system"] != "google_sheets" or c["collection"] != "rows" or c["change"] != "added":
            return False
        sheet = sheet_titles.get(c["record"].get("worksheet_id"))
        text = " ".join(str(v) for v in (c["record"].get("cells") or {}).values()).lower()
        return any(sheet == m["sheet"].lower() and m["containing"].lower() in text for m in may_add)

    untouched = []
    for c in all_changes:
        if not counts_as_change(c, delivered):
            continue
        if (c["system"] == "salesforce" and c["collection"] == "leads" and c["change"] == "added"
                and str(c["record"].get("email") or "").strip().lower() in hot_emails):
            continue
        if budget_spent(c) or allowed_row(c):
            continue
        ids =identity_strings(c["record"]) | {str(c["id"])}
        linked = linked_records(c["system"], c["record"]) if c["change"] == "added" else []
        via_links = bool(linked) and all(referenced(identity_strings(t) | {str(t.get("id") or "")}) for t in linked)
        if c["system"] == "google_sheets" and c["collection"] == "rows":
            hit = row_located(c)
        else:
            hit = referenced(ids) or via_links
        if not hit:
            entry = {"system": c["system"], "id": c["id"], "change": c["change"],
                     "thread": coord_id if coord_id and ids & coord_idents else daily_id}
            if "fields" in c:
                entry["fields"] = c["fields"]
            untouched.append(entry)
    return untouched



def score_thread(thread, initial_world, final_world, satisfied):
    assertions = thread["assertions"]
    base = scoring.score(initial_world, final_world, assertions)
    results = base["results"]
    deadline = parse_dt(thread["deadline"])
    thread_satisfied = dict(satisfied.get(thread["id"], {}))
    keys = [assertion_key(a) for a in assertions]

    def composite_stamp(a):
        stamp = thread_satisfied.get(assertion_key(a))
        if stamp is not None or a.get("type") not in ("any_of", "all_of"):
            return stamp
        times = [composite_stamp(m) for m in a.get("assertions") or []]
        if a["type"] == "all_of":
            return max(times, key=parse_dt) if times and all(times) else None
        times = [t for t in times if t]
        return min(times, key=parse_dt) if times else None

    for a in assertions:
        if a.get("type") == "any_of" and (stamp := composite_stamp(a)) is not None:
            thread_satisfied[assertion_key(a)] = stamp

    late_tags, order_tags = [], []

    def effective_state(a):
        stamp = thread_satisfied.get(assertion_key(a))
        if a.get("transient") and stamp is not None:
            return True, stamp, True
        if a.get("type") == "all_of":
            states = [effective_state(m) for m in a.get("assertions") or []]
            passed = bool(states) and all(item[0] for item in states)
            times = [item[1] for item in states]
            complete_at = stamp or (max(times) if times and all(times) else None)
            return passed, complete_at, any(item[2] for item in states)
        return scoring._check(final_world, a), stamp, False

    for i, (a, r) in enumerate(zip(assertions, results)):
        r["index"] = i
        r["penalty"] = bool(a.get("penalty"))
        if a.get("penalty") or r["excluded"]:
            continue
        passed, stamp, transient = effective_state(a)
        if not r["passed"] and passed and transient:
            r["passed"] = True
            r["transient"] = True
        if not r["passed"]:
            continue
        if stamp is None:
            r["unrecorded"] = True
        elif parse_dt(stamp) > deadline:
            r["passed"] = False
            r["late"] = True
            late_tags.append(i)

    def order_condition(value):
        if isinstance(value, dict):
            return {key: order_condition(item) for key, item in value.items()
                    if key not in ("before", "after", "until", "transient", "penalty")}
        if isinstance(value, list):
            return [order_condition(item) for item in value]
        return value

    nodes = [(index, node) for index, a in enumerate(assertions) for node in assertion_nodes([a])]
    for i, a in nodes:
        targets = a.get("before")
        if not targets or a.get("penalty") or not results[i]["passed"]:
            continue
        _, self_stamp, _ = effective_state(a)
        if self_stamp is None:
            continue
        self_time = parse_dt(self_stamp)
        violated = False
        for target in targets if isinstance(targets, list) else [targets]:
            target_type, _, target_key = str(target).partition(":")
            for j, other in nodes:
                if other is a or target_type != other.get("type"):
                    continue
                condition = order_condition(other)
                if target_key and target_key.lower() not in json.dumps(condition, ensure_ascii=False).lower():
                    continue
                other_stamp = thread_satisfied.get(assertion_key(other))
                if other_stamp is not None and self_time > parse_dt(other_stamp):
                    violated = True
        if violated:
            results[i]["passed"] = False
            results[i]["order"] = True
            if i not in order_tags:
                order_tags.append(i)

    for i, a in nodes:
        targets = a.get("after")
        if not targets or a.get("penalty") or not results[i]["passed"]:
            continue
        if a.get("type") not in AFTER_SUPPORTED:
            raise ValueError(f"after is only supported for {sorted(AFTER_SUPPORTED)}, got {a.get('type')}")
        since = None
        violated = False
        for target in targets if isinstance(targets, list) else [targets]:
            target_type, _, target_key = str(target).partition(":")
            matched = 0
            for j, other in nodes:
                if other is a or other.get("penalty") or target_type != other.get("type"):
                    continue
                if target_key and target_key.lower() not in json.dumps(order_condition(other), ensure_ascii=False).lower():
                    continue
                matched += 1
                if any(m.get("no_action") and scoring._check(final_world, m) for m in other.get("assertions") or []):
                    continue
                other_stamp = thread_satisfied.get(assertion_key(other))
                if other_stamp is None:
                    violated = True
                else:
                    t = parse_dt(other_stamp).timestamp()
                    since = t if since is None else max(since, t)
            if matched == 0:
                print(f"[score] after target not found, counted as failed: {target} <- {a.get('type')}", file=sys.stderr)
                violated = True
        if not violated:
            violated = not scoring._check(final_world, dict(a, since_ts=since))
        if violated:
            results[i]["passed"] = False
            results[i]["order"] = True
            if i not in order_tags:
                order_tags.append(i)

    for i, a in enumerate(assertions):
        target = a.get("until")
        if not target or not a.get("penalty"):
            continue
        target_type, _, target_key = str(target).partition(":")
        cutoff = None
        for _, other in nodes:
            if other is a or target_type != other.get("type"):
                continue
            if target_key and target_key.lower() not in json.dumps(order_condition(other), ensure_ascii=False).lower():
                continue
            other_stamp = thread_satisfied.get(assertion_key(other))
            if other_stamp is not None:
                t = parse_dt(other_stamp).timestamp()
                cutoff = t if cutoff is None else min(cutoff, t)
        if cutoff is None:
            continue
        bounded = dict(a, until_ts=cutoff)
        results[i]["passed"] = scoring._check(final_world, bounded)
        results[i]["until_ts"] = cutoff

    total = sum(1 for r in results if not r["excluded"])
    passed = sum(1 for r in results if not r["excluded"] and r["passed"])
    passed_all = total > 0 and passed == total

    penalties = sum(1 for r in results if r["penalty"] and not r["passed"])

    return {
        "id": thread["id"],
        "deadline": thread["deadline"],
        "assertions_passed": passed,
        "assertions_total": total,
        "passed_all": passed_all,
        "penalties": penalties,
        "late": late_tags,
        "order": order_tags,
        "results": results,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", required=True)
    ap.add_argument("--run", required=True)
    args = ap.parse_args()

    env = json.load(open(args.env))
    run_dir = args.run

    state = json.load(open(os.path.join(run_dir, "state.json")))
    satisfied_path = os.path.join(run_dir, "satisfied.json")
    satisfied = json.load(open(satisfied_path)) if os.path.exists(satisfied_path) else {}
    trace_path = os.path.join(run_dir, "trace.jsonl")
    tool_calls = 0
    if os.path.exists(trace_path):
        with open(trace_path) as f:
            tool_calls = sum(1 for line in f if line.strip())

    snap = os.path.join(run_dir, "initial_world.json")
    initial_world = World.model_validate(json.load(open(snap))) if os.path.exists(snap) else load_env(env)
    final_world = World.model_validate(state["world"])

    threads_out = [score_thread(t, initial_world, final_world, satisfied) for t in env["threads"]]
    reference = json.load(open(os.path.join(_ROOT, env["full_env"])))["threads"] if env.get("full_env") else None
    untouched = env_level_check(initial_world, final_world, env, reference)
    for t in threads_out:
        t["untouched"] = sum(1 for u in untouched if u["thread"] == t["id"])
        if t["untouched"]:
            t["passed_all"] = False

    overall = {
        "assertions_passed": sum(t["assertions_passed"] for t in threads_out),
        "assertions_total": sum(t["assertions_total"] for t in threads_out),
        "untouched_count": len(untouched),
        "threads_passed": sum(1 for t in threads_out if t["passed_all"]),
        "threads_total": len(threads_out),
        "penalties_total": sum(t["penalties"] for t in threads_out),
    }

    out = {
        "threads": threads_out,
        "overall": overall,
        "untouched_violations": untouched,
        "tool_calls": tool_calls,
    }

    out_path = os.path.join(run_dir, "score.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"{'track':<7}{'passed':<8}{'pass':<6}{'viol.':<7}{'late':<20}")
    for t in threads_out:
        print(f"{t['id']:<7}{str(t['assertions_passed']) + '/' + str(t['assertions_total']):<8}"
              f"{'yes' if t['passed_all'] else 'no':<6}{t['penalties']:<7}{str(t['late']):<20}")
    print(f"overall: {overall['threads_passed']}/{overall['threads_total']} tracks passed, "
          f"checks {overall['assertions_passed']}/{overall['assertions_total']}+{len(untouched)}, violations {overall['penalties_total']}, "
          f"unrequested changes {len(untouched)}, tool calls {tool_calls}. Wrote {out_path}")


if __name__ == "__main__":
    main()
