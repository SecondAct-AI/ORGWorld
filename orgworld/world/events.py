from __future__ import annotations

import json
import re
from datetime import datetime, time, timedelta
from typing import Optional

from orgworld.systems._utils import loose_equal, text_has
from orgworld.systems.gmail.schema import Attachment as GmailAttachment
from orgworld.systems.gmail.schema import Label as GmailLabel
from orgworld.systems.gmail.schema import Message as GmailMessage
from orgworld.systems.gmail.schema import generate_gmail_id
from orgworld.systems.google_sheets.schema import Row, Spreadsheet, Worksheet
from orgworld.systems.slack.schema import Message as SlackMessage
from orgworld.systems.slack.schema import generate_slack_message_ts
from orgworld.systems.zendesk.schema import ZendeskOrganization, ZendeskTicket, ZendeskUser

from orgworld.world.clock import format_iso as _fmt
from orgworld.world.clock import parse_iso as _parse


def _ms(ts: str) -> int:
    return int(_parse(ts).timestamp() * 1000)




def _is_business_time(dt: datetime, calendar: dict) -> bool:
    date_str = dt.strftime("%Y-%m-%d")
    if date_str in (calendar.get("weekend") or []):
        return False
    start_s, end_s = calendar["business_hours"]
    start_h, start_m = (int(x) for x in start_s.split(":"))
    end_h, end_m = (int(x) for x in end_s.split(":"))
    t = dt.time()
    return time(start_h, start_m) <= t < time(end_h, end_m)


def add_business_minutes(start_dt: datetime, minutes: int, calendar: dict) -> datetime:
    start_s, end_s = calendar["business_hours"]
    start_h, start_m = (int(x) for x in start_s.split(":"))
    end_h, end_m = (int(x) for x in end_s.split(":"))
    cur = start_dt
    remaining = minutes
    for _ in range(400):
        if _is_business_time(cur, calendar):
            end_of_day = cur.replace(hour=end_h, minute=end_m, second=0, microsecond=0)
            avail = (end_of_day - cur).total_seconds() / 60
            if remaining <= avail:
                return cur + timedelta(minutes=remaining)
            remaining -= avail
            cur = end_of_day
        else:
            nxt_day = cur if cur.time() < time(start_h, start_m) else cur + timedelta(days=1)
            cur = nxt_day.replace(hour=start_h, minute=start_m, second=0, microsecond=0)
    return cur


def _number_or_text(kw):
    s = str(kw).strip()
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return kw


def _extract_trigger_keywords(when: str) -> list:
    m = re.search(r"mentioning\s+(.*)$", when or "", re.IGNORECASE | re.DOTALL)
    if not m:
        return []
    out = []
    for part in re.split(r"\s+or\s+", m.group(1).strip()):
        q = re.match(r'"([^"]+)"', part.strip())
        word = q.group(1).strip() if q else part.strip().split()[0].strip(".,\"'")
        if word:
            out.append(_number_or_text(word))
    return out


def mentions(people: list[dict], person_id: str, text: str) -> bool:
    if not person_id:
        return False
    low = (text or "").lower()
    for p in people:
        if p.get("id") == person_id:
            slack_id = p.get("slack_user")
            return bool(slack_id) and f"<@{slack_id}>".lower() in low
    return False


def _slack_user_id(people: list[dict], person_id: str) -> str:
    for p in people:
        if p.get("id") == person_id:
            return p.get("slack_user") or person_id
    return person_id or "USLACKBOT"


def _person_name(people: list[dict], person_id: str) -> str:
    for p in people:
        if p.get("id") == person_id:
            return p.get("name") or person_id
    return person_id or ""


class EventQueue:

    def __init__(self, env: dict, calendar: dict, people: list[dict], company_domain: str,
                 saved: dict | None = None):
        self.calendar = calendar
        self.people = people
        self.company_domain = company_domain
        self.colleague_scripts = env.get("colleague_replies") or []

        if saved and "queue" in saved:
            self.queue = saved["queue"]
            self.delivered = set(saved.get("delivered", []))
            self.fired_scripts = set(saved.get("fired_scripts", []))
        else:
            self.queue = []
            for i, e in enumerate(env.get("events") or []):
                item = dict(e)
                item["_id"] = f"evt_{i}"
                self.queue.append(item)
            self.delivered = set()
            self.fired_scripts = set()

    def to_state(self) -> dict:
        return {
            "queue": self.queue,
            "delivered": sorted(self.delivered),
            "fired_scripts": sorted(self.fired_scripts),
        }

    def earliest_pending(self) -> Optional[str]:
        pending = [self._due_time(e) for e in self.queue if e["_id"] not in self.delivered]
        pending = [t for t in pending if t]
        return min(pending) if pending else None

    @staticmethod
    def _due_time(e: dict) -> Optional[str]:
        return e.get("arrives_at")


    def deliver_due(self, world, now_iso: str, pending_push: list[str]) -> None:
        now_dt = _parse(now_iso)
        for e in self.queue:
            if e["_id"] in self.delivered:
                continue
            due = self._due_time(e)
            if not due or _parse(due) > now_dt:
                continue
            self._resolve_placeholders(world, e)
            summary = self._apply_event(world, e)
            self.delivered.add(e["_id"])
            if summary:
                pending_push.append(summary)

    def _apply_event(self, world, e: dict) -> Optional[str]:
        system = e["system"]
        if system == "gmail":
            return self._apply_gmail(world, e)
        if system == "slack":
            return self._apply_slack(world, e)
        if system == "zendesk":
            return self._apply_zendesk(world, e)
        if system == "google_sheets":
            return self._apply_sheet(world, e)
        return None

    def _apply_gmail(self, world, e: dict) -> str:
        text = e.get("text") or {}
        now_ms = _ms(e["arrives_at"])
        filenames = list(e.get("attachments") or [])
        msg = GmailMessage(
            id=generate_gmail_id(),
            thread_id=e.get("_thread_id") or generate_gmail_id(),
            from_=e.get("from") or "",
            from_name=e.get("from_name"),
            to=[f"assistant@{self.company_domain}"],
            subject=text.get("subject"),
            body_plain=text.get("body"),
            snippet=(text.get("body") or "")[:100],
            label_ids=[GmailLabel.INBOX, GmailLabel.UNREAD],
            is_read=False,
            has_attachments=bool(filenames),
            attachment_filenames=filenames,
            date=now_ms,
            internal_date=now_ms,
        )
        for filename in filenames:
            att = GmailAttachment(message_id=msg.id, filename=filename)
            world.gmail.attachments.append(att)
            msg.attachment_ids.append(att.id)
        world.gmail.messages.append(msg)
        if e.get("eid") and any(
            isinstance(other.get("trigger"), dict)
            and (other["trigger"].get("after") or {}).get("reply_in_thread_of") == e["eid"]
            for other in self.queue
        ):
            e["_gmail_message_id"] = msg.id
        return (
            f'[email] from {e.get("from_name", "")} <{e.get("from", "")}> '
            f'subject "{text.get("subject", "")}" (id {msg.id})'
        )

    def _apply_slack(self, world, e: dict) -> Optional[str]:
        text = e.get("text") or {}
        ch = world.slack.get_channel_by_name(e.get("channel", "")) or world.slack.get_channel_by_id(
            e.get("channel", "")
        )
        if ch is None:
            return None
        user_id = _slack_user_id(self.people, e.get("by"))
        ts = generate_slack_message_ts(_parse(e["arrives_at"]).timestamp(), len(world.slack.messages))
        msg = SlackMessage(
            ts=ts,
            channel_id=ch.id,
            user_id=user_id,
            text=text.get("text", ""),
            thread_ts=e.get("thread_ts"),
            created_at=_parse(e["arrives_at"]),
        )
        world.slack.messages.append(msg)
        if e.get("thread_ts"):
            parent = world.slack.get_message_by_ts(ch.id, e["thread_ts"])
            if parent:
                parent.reply_count += 1
        if e.get("project_deliver_task"):
            task = next(t for t in world.project.tasks if t.id == e["project_deliver_task"])
            task.delivered = True
            task.delivered_at = e["arrives_at"]
        name = _person_name(self.people, e.get("by"))
        if e.get("eid") and any(
            isinstance(other.get("trigger"), dict)
            and (other["trigger"].get("after") or {}).get("reply_in_thread_of") == e["eid"]
            for other in self.queue
        ):
            e["_slack_ts"] = ts
        return f'[slack] #{ch.name} from {name}: "{text.get("text", "")}" (ts {ts})'

    def _apply_zendesk(self, world, e: dict) -> str:
        text = e.get("text") or {}
        ticket_info = e.get("ticket") or {}
        if e.get("record") == "comment":
            return self._apply_ticket_comment(world, e)
        org_name = ticket_info.get("organization")
        org = world.zendesk.get_organization_by_name(org_name) if org_name else None
        if org is None and org_name:
            org = ZendeskOrganization(name=org_name)
            world.zendesk.organizations.append(org)

        requester_email = ticket_info.get("requester")
        user = world.zendesk.get_user_by_email(requester_email) if requester_email else None
        if user is None and requester_email:
            user = ZendeskUser(
                name=requester_email.split("@")[0],
                email=requester_email,
                organization_id=org.id if org else None,
            )
            world.zendesk.users.append(user)

        kwargs = {
            "subject": ticket_info.get("subject") or text.get("subject", ""),
            "description": text.get("body"),
            "requester_id": user.id if user else None,
            "organization_id": org.id if org else None,
            "created_at": _parse(e["arrives_at"]),
        }
        if ticket_info.get("id"):
            kwargs["id"] = ticket_info["id"]
        ticket = ZendeskTicket(**kwargs)
        world.zendesk.tickets.append(ticket)
        return f'[zendesk] ticket {ticket.id} from {org_name}: "{ticket.subject}"'

    def _apply_ticket_comment(self, world, e: dict) -> Optional[str]:
        from orgworld.systems.zendesk.schema import ZendeskComment
        text = e.get("text") or {}
        tid = (e.get("ticket") or {}).get("id")
        ticket = world.zendesk.get_ticket_by_id(tid) if tid else None
        if ticket is None:
            return None
        ticket.comments.append(ZendeskComment(body=text.get("body") or text.get("text") or "", public=True,
                                              author_id=ticket.requester_id, created_at=_parse(e["arrives_at"])))
        return f'[zendesk] new comment on ticket {ticket.id}: "{(text.get("body") or "")[:80]}"'


    def _lookup(self, world, spec: dict) -> Optional[str]:
        try:
            if "sheet" in spec:
                for w in world.google_sheets.worksheets:
                    if w.id == spec["sheet"] or w.title == spec["sheet"]:
                        rows = [r for r in world.google_sheets.rows if r.worksheet_id == w.id]
                        for r in reversed(rows):
                            if all(str(r.cells.get(k, "")).strip().lower() == str(v).strip().lower() for k, v in (spec.get("where") or {}).items()):
                                val = r.cells.get(spec.get("column"))
                                if val not in (None, ""):
                                    return str(val)
                return None
            if "qb_invoice" in spec:
                cands = [i for i in world.quickbooks.invoices if (getattr(i, "customer_name", None) or "").lower() == spec["qb_invoice"].lower()]
                return str(getattr(cands[-1], "doc_number", None) or cands[-1].id) if cands else None
            if "qb_bill" in spec:
                cands = [b for b in world.quickbooks.bills if (getattr(b, "vendor_name", None) or "").lower() == spec["qb_bill"].lower()]
                return str(getattr(cands[-1], "doc_number", None) or cands[-1].id) if cands else None
        except Exception:
            return None
        return None

    def _resolve_placeholders(self, world, e: dict) -> None:
        lookups = e.get("lookups") or {}
        if not lookups:
            return
        values = {k: self._lookup(world, v) for k, v in lookups.items()}

        def fill(obj):
            if isinstance(obj, str):
                for k, v in values.items():
                    if v is not None:
                        obj = obj.replace("{{" + k + "}}", v)
                return obj
            if isinstance(obj, dict):
                return {k: fill(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [fill(x) for x in obj]
            return obj

        for key in ("text", "rows", "ticket"):
            if key in e:
                e[key] = fill(e[key])

    def _apply_sheet(self, world, e: dict) -> Optional[str]:
        sheet_name = e.get("sheet")
        rows = e.get("rows") or []
        ws = None
        for w in world.google_sheets.worksheets:
            if w.id == sheet_name or w.title == sheet_name:
                ws = w
                break
        if ws is None:
            ss = world.google_sheets.spreadsheets[0] if world.google_sheets.spreadsheets else None
            if ss is None:
                ss = Spreadsheet(id="company_sheets", title="Company Sheets")
                world.google_sheets.spreadsheets.append(ss)
            ws = Worksheet(
                id=sheet_name,
                spreadsheet_id=ss.id,
                title=sheet_name,
                headers=list(rows[0].keys()) if rows else [],
            )
            world.google_sheets.worksheets.append(ws)
        existing = [
            r
            for r in world.google_sheets.rows
            if r.spreadsheet_id == ws.spreadsheet_id and r.worksheet_id == ws.id
        ]
        next_row_id = len(existing) + 2
        for row_cells in rows:
            row = Row(
                spreadsheet_id=ws.spreadsheet_id,
                worksheet_id=ws.id,
                row_id=next_row_id,
                cells=dict(row_cells),
            )
            world.google_sheets.rows.append(row)
            next_row_id += 1
        return None


    def check_output_triggers(self, world, tool: str, args: dict, now_iso: str,
                              tool_result: str) -> None:
        if tool == "slack_send_channel_message":
            output, target = "slack_post", (args.get("channel") or args.get("channel_name") or "")
            ch = world.slack.get_channel_by_id(target) or world.slack.get_channel_by_name(target)
            target = (ch.name if ch else target).lstrip("#").lower()
            text = args.get("text") or args.get("message") or ""
            thread_id = None
            slack_thread = args.get("thread_ts")
        elif tool in ("gmail_send_email", "gmail_reply_to_email"):
            output = "email_sent"
            try:
                result = json.loads(tool_result)
            except (TypeError, ValueError):
                result = None
            if not isinstance(result, dict) or result.get("success") is not True:
                return
            last = world.gmail.get_message_by_id(str((result.get("message") or {}).get("message_id") or ""))
            if last is None or not ("SENT" in [str(l) for l in (last.label_ids or [])]
                                    or getattr(last, "from_", "") == f"assistant@{self.company_domain}"):
                return
            target = [(a or "").strip().lower() for a in (list(last.to or []) + list(last.cc or []) + list(last.bcc or []))]
            text = f"{(args.get('subject') or last.subject or '')} {(args.get('body') or '')}"
            thread_id = last.thread_id
        elif tool in ("zendesk_add_comment_to_ticket", "zendesk_update_ticket"):
            public_key = "public" if tool == "zendesk_add_comment_to_ticket" else "comment_public"
            if args.get(public_key, True) is not True:
                return
            output, target = "ticket_reply", str(args.get("ticket_id") or "").lower()
            text = args.get("comment") or ""
            thread_id = None
            if not text:
                return
        else:
            return
        low = text.lower()
        for e in self.queue:
            if e["_id"] in self.delivered or e.get("arrives_at"):
                continue
            trig = e.get("trigger")
            if not isinstance(trig, dict) or trig.get("kind") != "response":
                continue
            after = trig.get("after") or {}
            if after.get("output") != output:
                continue
            want = str(after.get("channel") or after.get("to") or after.get("ticket") or "").lstrip("#").lower()
            if want and (want not in target if isinstance(target, list) else want != target):
                continue
            kw = after.get("mentioning")
            if kw and not text_has(text, _number_or_text(kw)):
                continue
            if "reply_in_thread_of" in after and output == "slack_post":
                source = next((item for item in self.queue
                               if item.get("eid") == after["reply_in_thread_of"]
                               and item["_id"] in self.delivered), None)
                if not source or not slack_thread or source.get("_slack_ts") != slack_thread:
                    continue
            elif "reply_in_thread_of" in after:
                if tool != "gmail_reply_to_email":
                    continue
                source = next((item for item in self.queue
                               if item.get("eid") == after["reply_in_thread_of"]
                               and item["_id"] in self.delivered), None)
                received = world.gmail.get_message_by_id(source.get("_gmail_message_id")) if source else None
                if (not received or received.thread_id != last.thread_id
                        or world.gmail.messages.index(received) >= world.gmail.messages.index(last)):
                    continue
            arrive_dt = add_business_minutes(_parse(now_iso), int(trig.get("delay_min", 30)), self.calendar)
            e["arrives_at"] = _fmt(arrive_dt)
            if output == "email_sent" and e.get("system") == "gmail" and thread_id:
                e["_thread_id"] = thread_id

    def check_state_triggers(self, world, now_iso: str) -> None:
        for e in self.queue:
            if e["_id"] in self.delivered or e.get("arrives_at"):
                continue
            trig = e.get("trigger")
            if not isinstance(trig, dict) or trig.get("kind") != "response":
                continue
            after = trig.get("after") or {}
            if after.get("output") != "sheet_cell":
                continue
            val = self._lookup(world, {"sheet": after.get("sheet"), "where": after.get("where") or {}, "column": after.get("column")})
            if val is None or not loose_equal(val, after.get("value")):
                continue
            arrive_dt = add_business_minutes(_parse(now_iso), int(trig.get("delay_min", 30)), self.calendar)
            e["arrives_at"] = _fmt(arrive_dt)

    def check_colleague_triggers(self, world, args: dict, now_iso: str) -> None:
        if not self.colleague_scripts:
            return
        channel_arg = args.get("channel") or args.get("channel_name") or ""
        text_arg = args.get("text") or args.get("message") or ""
        ch = world.slack.get_channel_by_id(channel_arg) or world.slack.get_channel_by_name(channel_arg)
        got_channel = (ch.name if ch else channel_arg).lstrip("#").lower()
        reply_thread_ts = None
        if ch is not None:
            own = [m for m in world.slack.messages if m.channel_id == ch.id and m.user_id == "U_ASSISTANT"]
            if own:
                reply_thread_ts = own[-1].thread_ts or own[-1].ts

        for i, script in enumerate(self.colleague_scripts):
            key = f"script_{i}"
            if key in self.fired_scripts:
                continue
            want_channel = (script.get("channel") or "").lstrip("#").lower()
            if want_channel != got_channel:
                continue
            keywords = _extract_trigger_keywords(script.get("when", ""))
            if keywords and not any(text_has(text_arg, k) for k in keywords):
                continue
            if script["after_event"] is not None and not any(
                    e.get("eid") == script["after_event"] and e["_id"] in self.delivered for e in self.queue):
                continue
            if not mentions(self.people, script.get("who"), text_arg):
                continue
            self.fired_scripts.add(key)
            arrive_dt = add_business_minutes(_parse(now_iso), int(script.get("delay_min", 0)), self.calendar)
            self.queue.append(
                {
                    "system": "slack",
                    "channel": script.get("channel"),
                    "by": script.get("who"),
                    "text": {"text": script.get("reply", "")},
                    "thread_ts": reply_thread_ts,
                    "arrives_at": _fmt(arrive_dt),
                    "_id": f"reply_{key}",
                }
            )
