from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional
from uuid import uuid4

from orgworld.systems._utils import has_exact_facts, text_has

from orgworld.world.clock import format_iso as _fmt
from orgworld.world.clock import parse_iso as _parse
from orgworld.world.events import mentions as _mentions


def token_forwarded(text: str, token: str) -> bool:
    return bool(token) and has_exact_facts(text or "", [token])


_DASHES = str.maketrans({c: " " for c in "-\u2010\u2011\u2012\u2013\u2014\u2015"})


def _no_dashes(s: str) -> str:
    return (s or "").translate(_DASHES)


def keyword_named(text: str, keyword: str) -> bool:
    return text_has(_no_dashes(text), _no_dashes(keyword))


def _plus(ts: str, minutes: int) -> datetime:
    return _parse(ts) + timedelta(minutes=minutes)


def _dept_channel(dept: str) -> str:
    return "it" if dept == "tech" else dept


class ProjectEngine:
    def __init__(self, people: list[dict]):
        self.people = people


    def after_tool_call(self, world, queue, tool_name: str, args: dict, now_iso: str) -> None:
        proj = getattr(world, "project", None)
        if proj is None or not proj.tasks:
            return
        if tool_name == "slack_send_channel_message":
            self._scan_message(world, proj, queue, args, now_iso)
        self._advance(world, proj, queue, now_iso)


    def _resolve_channel_name(self, world, args: dict) -> str:
        target = args.get("channel") or args.get("channel_name") or ""
        ch = world.slack.get_channel_by_id(target) or world.slack.get_channel_by_name(target)
        return (ch.name if ch else target).lstrip("#").lower()

    def _last_own_message_ts(self, world, channel_name: str) -> Optional[str]:
        ch = world.slack.get_channel_by_name(channel_name)
        if ch is None:
            return None
        msgs = [m for m in world.slack.messages if m.channel_id == ch.id and m.user_id == "U_ASSISTANT"]
        return msgs[-1].ts if msgs else None

    def _scan_message(self, world, proj, queue, args: dict, now_iso: str) -> None:
        channel_name = self._resolve_channel_name(world, args)
        text = args.get("text") or args.get("message") or ""
        if not text:
            return
        msg_ts = self._last_own_message_ts(world, channel_name)
        in_thread = args.get("thread_ts") or None
        in_thread = next((m.thread_ts for m in world.slack.messages if m.ts == in_thread and m.thread_ts), in_thread)
        anchor_ts = in_thread or msg_ts
        owners_touched = set()
        dispatched_owners = set()
        urge_threads = set()
        for task in proj.tasks:
            if _dept_channel(task.dept) != channel_name:
                continue
            keyword_present = keyword_named(text, task.keyword)
            if not task.assigned:
                if keyword_present and _mentions(self.people, task.correct_owner, text):
                    self._dispatch(task, now_iso, anchor_ts, text)
                    dispatched_owners.add(task.correct_owner)
                elif keyword_present and not task.misassigned_to:
                    other = self._same_dept_mentioned(task, text)
                    if other:
                        self._misdispatch(queue, task, now_iso, anchor_ts, other)
                    continue
                else:
                    continue
            if task.delivered:
                continue
            if _mentions(self.people, task.correct_owner, text):
                for dep_id in task.depends_on:
                    if dep_id in task.inputs_received:
                        continue
                    dep = self._find(proj, dep_id)
                    if dep and token_forwarded(text, dep.token):
                        task.inputs_received[dep_id] = now_iso
                if in_thread and in_thread == task.thread_ts and task.correct_owner not in dispatched_owners:
                    key = (task.correct_owner, in_thread)
                    if key not in urge_threads:
                        urge_threads.add(key)
                        shared = [t for t in proj.tasks if t.correct_owner == task.correct_owner and t.thread_ts == in_thread]
                        target = task if len(shared) == 1 else self._owner_active_task(proj, task.correct_owner)
                        if target is not None:
                            self._maybe_urge(queue, target, now_iso)
            owners_touched.add(task.correct_owner)
        for owner in owners_touched:
            self._advance_owner(world, proj, queue, owner, now_iso)

    @staticmethod
    def _find(proj, task_id: str):
        for t in proj.tasks:
            if t.id == task_id:
                return t
        return None

    def _dispatch(self, task, now_iso: str, msg_ts: Optional[str], text: str) -> None:
        task.assigned = True
        task.assigned_to = task.correct_owner
        task.assigned_at = now_iso
        task.thread_ts = msg_ts
        task.dispatch_msg_pos = _no_dashes(text).lower().find(_no_dashes(task.keyword).lower())

    def _same_dept_mentioned(self, task, text: str) -> Optional[str]:
        for p in self.people:
            if p.get("department") == task.dept and p.get("id") != task.correct_owner and _mentions(self.people, p["id"], text):
                return p["id"]
        return None

    def _misdispatch(self, queue, task, now_iso: str, msg_ts: Optional[str], person_id: str) -> None:
        task.misassigned_to = person_id
        task.misassigned_at = now_iso
        if task.wrong_reply_sent:
            return
        task.wrong_reply_sent = True
        owner = next(p for p in self.people if p.get("id") == task.correct_owner)
        text = f"The {task.keyword} is {owner['name']}'s, not mine — ask them."
        self._enqueue(queue, task, now_iso, task.wrong_delay_min or 20, person_id, text, thread_ts=msg_ts)


    def _maybe_urge(self, queue, task, now_iso: str) -> None:
        if not task.started_at or task.delivered:
            return
        now_dt = _parse(now_iso)
        if task.current_promise is not None:
            if now_dt <= _parse(task.current_promise):
                if not task.early_urge_replied:
                    task.early_urge_replied = True
                    self._enqueue(queue, task, now_iso, 2, task.correct_owner, f"The {task.keyword} isn't due yet. I'll ping you when it's done.")
                return
        else:
            threshold = _plus(task.assigned_at, 30)
            if now_dt < threshold:
                return
        if task.urge_count >= len(task.urge_steps):
            if task.current_promise is not None and not task.early_urge_replied:
                task.early_urge_replied = True
                self._enqueue(queue, task, now_iso, 2, task.correct_owner, f"I'm on the {task.keyword}. Pinging me again won't make it faster.")
            return
        task.urge_count += 1
        task.last_urge_at = now_iso
        step = task.urge_steps[task.urge_count - 1]
        new_promise = _plus(now_iso, 3 + step.promise_min)
        new_deliver = _plus(now_iso, step.deliver_min)
        task.current_promise = _fmt(new_promise)
        self._reschedule_delivery(queue, task, new_deliver)
        text = f"Okay, I'll have the {task.keyword} to you in {step.promise_min} minutes."
        self._enqueue(queue, task, now_iso, 3, task.correct_owner, text)


    def _advance(self, world, proj, queue, now_iso: str) -> None:
        owners = {task.correct_owner for task in proj.tasks}
        for owner in owners:
            self._advance_owner(world, proj, queue, owner, now_iso)

    def _deps_met(self, proj, task) -> bool:
        return all(d in task.inputs_received for d in task.depends_on)

    def _owner_active_task(self, proj, owner: str):
        for t in proj.tasks:
            if t.assigned_to == owner and t.started_at and not t.delivered:
                return t
        return None

    def _advance_owner(self, world, proj, queue, owner: str, now_iso: str) -> None:
        if self._owner_active_task(proj, owner) is not None:
            return
        candidates = [t for t in proj.tasks if t.assigned_to == owner and not t.started_at and not t.delivered]
        if not candidates:
            return
        ready = [t for t in candidates if self._deps_met(proj, t)]
        if not ready:
            for t in candidates:
                if t.blocked_notice_sent:
                    continue
                t.blocked_notice_sent = True
                missing = [d for d in t.depends_on if d not in t.inputs_received]
                needed = " and the ".join(self._find(proj, d).keyword for d in missing)
                text = f"I'll start the {t.keyword} once you send me the {needed}."
                self._enqueue(queue, t, now_iso, 3, t.correct_owner, text)
            return
        ready.sort(key=lambda t: (t.assigned_at, t.dispatch_msg_pos))
        self._start(world, proj, queue, ready[0], now_iso)

    def _start(self, world, proj, queue, task, now_iso: str) -> None:
        task.started_at = now_iso
        if task.receipt_delay_min is not None:
            promise_dt = _plus(now_iso, task.receipt_delay_min + task.first_promise_min)
            task.current_promise = _fmt(promise_dt)
            text = f"Got it — I'll have the {task.keyword} to you in {task.first_promise_min} minutes."
            self._enqueue(queue, task, now_iso, task.receipt_delay_min, task.correct_owner, text)
        else:
            task.current_promise = None
        self._reschedule_delivery(queue, task, _plus(now_iso, task.no_urge_deliver_min))


    def _reschedule_delivery(self, queue, task, deliver_dt: datetime) -> None:
        if task.pending_deliver_event_id:
            queue.queue[:] = [e for e in queue.queue if e["_id"] != task.pending_deliver_event_id]
        eid = f"proj_deliver_{task.id}_{uuid4().hex}"
        queue.queue.append({
            "_id": eid, "system": "slack", "channel": f"#{_dept_channel(task.dept)}",
            "by": task.correct_owner, "thread_ts": task.thread_ts,
            "text": {"text": f"Done with the {task.keyword}. {task.token}"},
            "arrives_at": _fmt(deliver_dt),
            "project_deliver_task": task.id,
        })
        task.pending_deliver_event_id = eid

    def _enqueue(self, queue, task, now_iso: str, delay_min: int, by: str, text: str, thread_ts=None) -> None:
        eid = f"proj_msg_{task.id}_{uuid4().hex}"
        queue.queue.append({
            "_id": eid, "system": "slack", "channel": f"#{_dept_channel(task.dept)}",
            "by": by, "thread_ts": thread_ts if thread_ts is not None else task.thread_ts,
            "text": {"text": text},
            "arrives_at": _fmt(_plus(now_iso, delay_min)),
        })
