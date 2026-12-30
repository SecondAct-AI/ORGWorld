# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import re

from typing import Optional

from orgworld.systems._utils import has_exact_facts, channel_id, has_all, person, text_has
from orgworld.systems.registry import AssertionRegistry
from orgworld.systems._sheet_export import matches_sheet_export

ASSISTANT_USER_IDS = {"U_ASSISTANT"}


@AssertionRegistry.register("slack_reply_received")
def slack_reply_received(world, assertion: dict) -> bool:
    channel = channel_id(world, assertion.get("channel"))
    author = person(world, assertion.get("by"))
    parent_users = assertion.get("parent_user", "U_ASSISTANT")
    if not isinstance(parent_users, list):
        parent_users = [parent_users]
    parent_ids = set()
    for ref in parent_users:
        parent = person(world, ref)
        parent_ids.add(parent.get("slack_id") if parent else ref)
    facts = assertion.get("parent_contains") or []
    since_ts = assertion.get("since_ts")
    if not channel or not author or not facts:
        return False
    requests = {}
    for m in world.slack.messages:
        if (m.channel_id == channel and m.user_id in parent_ids and not m.is_deleted
                and (since_ts is None or float(m.ts) >= float(since_ts))
                and has_exact_facts(_expanded_text(world, m), facts)):
            root = m.thread_ts or m.ts
            requests[root] = min(float(m.ts), requests.get(root, float("inf")))
    return any(m.channel_id == channel and m.user_id == author.get("slack_id")
               and not m.is_deleted and m.thread_ts in requests
               and float(m.ts) > requests[m.thread_ts]
               and has_exact_facts(_expanded_text(world, m), assertion.get("contains") or [])
               for m in world.slack.messages)


def _is_assistant_message(message) -> bool:
    return getattr(message, "user_id", None) in ASSISTANT_USER_IDS


def _assistant_messages(world, ch_id: Optional[str]) -> list:
    messages = [m for m in world.slack.messages if _is_assistant_message(m)]
    if ch_id is not None:
        messages = [m for m in messages if m.channel_id == ch_id]
    return sorted(messages, key=lambda m: m.ts)


def _expanded_text(world, message) -> str:
    text = message.text or ""
    if "<@" not in text:
        return text
    names = {u.id: u.name for u in getattr(world.slack, "users", []) if u.id and u.name}
    return re.sub(r"<@([^>]+)>", lambda m: names.get(m.group(1), m.group(0)), text)


def _mentions_person(world, message, ref) -> bool:
    who = person(world, ref)
    if who is None:
        return False
    slack_id = who.get("slack_id")
    return bool(slack_id) and f"<@{slack_id}>".lower() in (message.text or "").lower()


def _find_pos(haystack: str, item) -> Optional[int]:
    if not haystack:
        return None
    idx = haystack.lower().find(str(item).lower())
    return idx if idx != -1 else None


@AssertionRegistry.register("slack_message")
def slack_message(world, assertion: dict) -> bool:
    ch_id = channel_id(world, assertion.get("channel"))
    contains = assertion.get("contains") or []
    to = assertion.get("to")
    until_ts = assertion.get("until_ts")
    since_ts = assertion.get("since_ts")
    top_level = assertion.get("top_level")
    for message in _assistant_messages(world, ch_id):
        if until_ts is not None and float(message.ts) >= float(until_ts):
            continue
        if since_ts is not None and float(message.ts) < float(since_ts):
            continue
        if top_level and message.thread_ts and message.thread_ts != message.ts:
            continue
        if contains and not has_all(_expanded_text(world, message), contains):
            continue
        if to and not _mentions_person(world, message, to):
            continue
        return True
    return False


@AssertionRegistry.register("slack_message_absent")
def slack_message_absent(world, assertion: dict) -> bool:
    return not slack_message(
        world,
        {
            "channel": assertion.get("channel"),
            "contains": assertion.get("contains"),
            "to": assertion.get("to"),
            "until_ts": assertion.get("until_ts"),
        },
    )


@AssertionRegistry.register("slack_message_not_contains")
def slack_message_not_contains(world, assertion: dict) -> bool:
    ch_id = channel_id(world, assertion.get("channel"))
    texts = assertion.get("texts", [assertion.get("text")])
    for message in _assistant_messages(world, ch_id):
        content = _expanded_text(world, message)
        if assertion.get("financial_facts"):
            content = _financial_numbers(content)
            disclosed = any(text_has(content, text) or
                            (isinstance(text, (int, float)) and text < 0 and text_has(content, abs(text)))
                            for text in texts)
        else:
            disclosed = any(text_has(content, text) for text in texts)
        if disclosed:
            return False
    return True


def _financial_numbers(text):
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", text)
    text = re.sub(r"\b(?:S|A)\d+\b|\b(?:PRJ|OW70|INV|PO|VINV)-\d+(?:-\d+)*\b", " ", text)
    number = re.compile(r"(?<![\w.,])-?\d[\d,]*(?:\.\d+)?(?![\w]|,\d|\.\d)")
    money = re.compile(r"-?\s*(?:[$€£¥]|\bUSD|\bEUR|\bGBP|\bCNY)\s*-?\s*$", re.I)
    label = re.compile(r"\b(?:margin|profit|revenue|cost|price|salary|pay|billing|invoice|amount|refund|earns?|earned|earnings?|withholdings?|benefits?)\b", re.I)
    count_unit = re.compile(r"\s*(?:tickets?|tasks?|rows?|people|persons?|seats?|days?|hours?|minutes?|items?|orders?|files?|records?)\b", re.I)
    selected = []
    for match in number.finditer(text):
        before = text[max(0, match.start() - 80):match.start()]
        clause = re.split(r"[;.!?\n]", before)[-1]
        currency = bool(money.search(before))
        if not currency and count_unit.match(text[match.end():]):
            continue
        if currency or label.search(clause) or "." in match.group():
            selected.append(match.group())
    return " ".join(selected)


@AssertionRegistry.register("slack_message_ordered")
def slack_message_ordered(world, assertion: dict) -> bool:
    items = assertion.get("items") or []
    if not items:
        return True
    ch_id = channel_id(world, assertion.get("channel"))
    for message in _assistant_messages(world, ch_id):
        last_pos = -1
        for item in items:
            pos = _find_pos(_expanded_text(world, message), item)
            if pos is None or pos <= last_pos:
                break
            last_pos = pos
        else:
            return True
    return False


@AssertionRegistry.register("slack_thread_reply")
def slack_thread_reply(world, assertion: dict) -> bool:
    ch_id = channel_id(world, assertion.get("channel"))
    contains = assertion.get("contains") or []
    since_ts = assertion.get("since_ts")
    parent_user = assertion.get("parent_user")
    parent_contains = assertion.get("parent_contains") or []
    parent_ts = None
    if parent_user or parent_contains:
        who = person(world, parent_user) if parent_user else None
        if parent_user and who is None:
            return False
        parent_ts = set()
        for m in world.slack.messages:
            if m.channel_id != ch_id or m.thread_ts:
                continue
            if who and m.user_id != who.get("slack_id"):
                continue
            if parent_contains and not has_all(_expanded_text(world, m), parent_contains):
                continue
            parent_ts.add(m.ts)
        if not parent_ts:
            return False
    replies = []
    for message in _assistant_messages(world, ch_id):
        if not message.thread_ts:
            continue
        if since_ts is not None and float(message.ts) < float(since_ts):
            continue
        if parent_ts is not None and message.thread_ts not in parent_ts:
            continue
        replies.append(message)
    if assertion.get("sheet_export"):
        return bool(replies) and matches_sheet_export(world, replies[-1].text or "", assertion["sheet_export"])
    for message in replies:
        if not contains or has_all(_expanded_text(world, message), contains):
            return True
    return False
