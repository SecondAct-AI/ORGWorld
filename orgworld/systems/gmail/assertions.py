# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import re

from orgworld.systems.registry import AssertionRegistry
from orgworld.systems._utils import has_exact_facts, text_has, has_all, person, channel_id
from orgworld.systems._templates import matches_template
from orgworld.systems._sheet_export import matches_json_object, matches_sheet_export


def _to_email(world, ref):
    if not ref:
        return None
    p = person(world, ref)
    if p and p.get("email"):
        return str(p["email"]).strip().lower()
    return str(ref).strip().lower()


def _opened_ms(world):
    from datetime import datetime
    return int(datetime.fromisoformat(world.meta.opened_at.replace("Z", "+00:00")).timestamp() * 1000)


def _sent_messages(world):
    opened = _opened_ms(world)
    return [m for m in getattr(world.gmail, "messages", [])
            if "SENT" in (m.label_ids or []) and (m.internal_date is None or m.internal_date >= opened)]


def _messages_to(world, to_email):
    if not to_email:
        return []
    return [
        m
        for m in _sent_messages(world)
        if any((addr or "").strip().lower() == to_email for addr in (m.to or []))
    ]


def _messages_reaching(world, to_email):
    if not to_email:
        return []
    return [
        m
        for m in _sent_messages(world)
        if any((addr or "").strip().lower() == to_email
               for addr in list(m.to or []) + list(getattr(m, "cc", None) or []) + list(getattr(m, "bcc", None) or []))
    ]


def _subject_body(m):
    return f"{m.subject or ''} {m.body_plain or ''}"


@AssertionRegistry.register("email_reply_sent")
def email_reply_sent(world, assertion: dict) -> bool:
    recipient = _to_email(world, assertion.get("to"))
    facts = assertion.get("parent_contains") or []
    if not recipient or not facts:
        return False
    since_ts = assertion.get("since_ts")
    since_message_index = assertion.get("since_message_index")
    incoming = [m for m in world.gmail.messages
                if "SENT" not in (m.label_ids or []) and m.from_.strip().lower() == recipient
                and m.internal_date is not None and has_exact_facts(_subject_body(m), facts)]
    positions = {message.id: index for index, message in enumerate(world.gmail.messages)}
    replies = [sent for sent in _messages_to(world, recipient) if any(sent.thread_id == received.thread_id
               and sent.internal_date is not None and sent.internal_date >= received.internal_date
               and positions[sent.id] > positions[received.id]
               and (since_ts is None or sent.internal_date / 1000 >= float(since_ts))
               and (since_message_index is None or positions[sent.id] >= since_message_index)
               for received in incoming)]
    if assertion.get("sheet_export"):
        return bool(replies) and matches_sheet_export(world, replies[-1].body_plain or "", assertion["sheet_export"])
    if "json_body_equals" in assertion:
        return bool(replies) and matches_json_object(replies[-1].body_plain or "", assertion["json_body_equals"])
    return any(has_exact_facts(_subject_body(sent), assertion.get("contains") or []) for sent in replies)


@AssertionRegistry.register("email_sent")
def email_sent(world, assertion: dict) -> bool:
    to_email = _to_email(world, assertion.get("to"))
    if not to_email:
        return False
    contains = assertion.get("contains") or []
    template = assertion.get("template")
    cc = assertion.get("cc")
    cc_email = _to_email(world, cc) if cc else None
    since_ts = assertion.get("since_ts")
    since_message_index = assertion.get("since_message_index")
    positions = {message.id: index for index, message in enumerate(world.gmail.messages)}

    for m in _messages_reaching(world, to_email):
        if since_ts is not None and (m.internal_date is None or m.internal_date / 1000 < float(since_ts)):
            continue
        if since_message_index is not None and positions[m.id] < since_message_index:
            continue
        if not has_all(_subject_body(m), contains):
            continue
        if cc_email and not any(
            (addr or "").strip().lower() == cc_email for addr in (m.cc or [])
        ):
            continue
        if template and not matches_template(world, template, m.body_plain or ""):
            continue
        return True
    return False


@AssertionRegistry.register("email_not_sent")
def email_not_sent(world, assertion: dict) -> bool:
    to_email = _to_email(world, assertion.get("to"))
    if not to_email:
        return True
    contains = assertion.get("contains") or []
    template = assertion.get("template")
    until_ts = assertion.get("until_ts")
    return not any(
        has_all(_subject_body(m), contains) and (not template or matches_template(world, template, m.body_plain or ""))
        and (until_ts is None or m.internal_date is None or m.internal_date / 1000 < float(until_ts))
        for m in _messages_reaching(world, to_email)
    )


@AssertionRegistry.register("email_not_contains")
def email_not_contains(world, assertion: dict) -> bool:
    to_email = _to_email(world, assertion.get("to"))
    text = assertion.get("text")
    if not to_email or not text:
        return True
    for m in _messages_reaching(world, to_email):
        if text_has(_subject_body(m), text):
            return False
    return True


@AssertionRegistry.register("email_has_label")
def email_has_label(world, assertion: dict) -> bool:
    from_email = _to_email(world, assertion.get("email_from"))
    label = assertion.get("label")
    if not from_email or not label:
        return False

    needle = str(label).strip().lower()
    matching = {needle}
    for lbl in getattr(world.gmail, "labels", []):
        lbl_id = (lbl.id or "").strip().lower()
        lbl_name = (lbl.name or "").strip().lower()
        if lbl_id == needle or lbl_name == needle:
            matching.add(lbl_id)
            matching.add(lbl_name)

    for m in getattr(world.gmail, "messages", []):
        if (m.from_ or "").strip().lower() != from_email:
            continue
        msg_labels = {str(l).strip().lower() for l in (m.label_ids or [])}
        if msg_labels & matching:
            return True
    return False


@AssertionRegistry.register("email_ordered")
def email_ordered(world, assertion: dict) -> bool:
    to_email = _to_email(world, assertion.get("to"))
    items = assertion.get("items") or []
    if not to_email or not items:
        return False

    for m in _messages_to(world, to_email):
        body_low = (m.body_plain or "").lower()
        positions = []
        found_all = True
        for item in items:
            idx = body_low.find(str(item).strip().lower())
            if idx == -1:
                found_all = False
                break
            positions.append(idx)
        if found_all and all(
            positions[i] < positions[i + 1] for i in range(len(positions) - 1)
        ):
            return True
    return False


@AssertionRegistry.register("reply_contains")
def reply_contains(world, assertion: dict) -> bool:
    to = assertion.get("to")
    contains = assertion.get("contains") or []
    to_str = str(to) if to is not None else ""

    if "#" in to_str:
        m = re.search(r"#\S+", to_str)
        chan_ref = m.group(0) if m else to_str
        cid = channel_id(world, chan_ref)
        if not cid:
            return False
        for msg in getattr(world.slack, "messages", []):
            if msg.channel_id != cid:
                continue
            if msg.user_id != "U_ASSISTANT":
                continue
            if not msg.thread_ts:
                continue
            if has_all(msg.text or "", contains):
                return True
        return False

    return email_sent(world, {"to": to, "contains": contains})
