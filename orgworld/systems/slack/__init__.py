# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
import pathlib
from datetime import datetime

from . import assertions
from .schema import Channel, Message, State, User, generate_slack_message_ts
from .tools import TOOLS, REQUIRED, slack_send_channel_message

__all__ = ["State", "TOOLS", "load", "smoke"]

_RECIPE_DIR = pathlib.Path(__file__).resolve().parents[2]


def _assistant_settings() -> dict:
    settings = json.loads((_RECIPE_DIR / "settings.json").read_text())
    return settings["slack"]["assistant"]


def _parse_dt(value):
    if not value:
        return None
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def load(world, env):
    slack = env.get("world", {}).get("slack", {})
    people = env.get("people", [])

    id_to_person = {p["id"]: p for p in people}

    for p in people:
        world.slack.users.append(
            User(
                id=p.get("slack_user") or p["id"],
                username=p.get("id"),
                name=p.get("name", ""),
                email=p.get("email"),
                title=p.get("title"),
                is_admin=(p.get("id") == "ceo"),
            )
        )

    assistant = _assistant_settings()
    domain = env.get("company", {}).get("domain", "")
    assistant_id = assistant["slack_user"]
    world.slack.users.append(
        User(
            id=assistant_id,
            username=assistant.get("username"),
            name=assistant.get("name", ""),
            email=f"{assistant.get('email_prefix')}@{domain}" if domain else None,
            title=assistant.get("title"),
            is_admin=False,
        )
    )

    def resolve_member_ids(members):
        if members == "all":
            return [p.get("slack_user") or p["id"] for p in people]
        ids = []
        for token in members:
            matched = False
            for p in people:
                if p.get("department") == token:
                    ids.append(p.get("slack_user") or p["id"])
                    matched = True
            if not matched and token in id_to_person:
                p = id_to_person[token]
                ids.append(p.get("slack_user") or p["id"])
        return ids

    channel_name_to_id = {}
    for name, ch in slack.get("channels", {}).items():
        channel_id = ch.get("id")
        channel_name_to_id[name] = channel_id
        world.slack.channels.append(
            Channel(
                id=channel_id,
                name=name,
                is_general=(name == "general"),
                purpose=ch.get("purpose"),
                member_ids=resolve_member_ids(ch.get("members", [])) + [assistant_id],
            )
        )

    ts_by_seed_id: dict = {}
    for msg in slack.get("messages", []):
        created_dt = _parse_dt(msg.get("created_at"))
        base_dt = created_dt or _parse_dt(world.meta.current_time)
        ts = generate_slack_message_ts(base_dt.timestamp(), len(world.slack.messages))
        parent_ts = ts_by_seed_id.get(msg.get("reply_to")) if msg.get("reply_to") else None
        m = Message(
            ts=ts,
            channel_id=msg.get("channel_id") or channel_name_to_id.get((msg.get("channel") or "").lstrip("#")),
            user_id=msg.get("user_id") or msg.get("user", ""),
            text=msg.get("text", ""),
            created_at=created_dt,
            thread_ts=parent_ts,
        )
        world.slack.messages.append(m)
        if msg.get("id"):
            ts_by_seed_id[msg["id"]] = ts
        if parent_ts:
            for parent in world.slack.messages:
                if parent.ts == parent_ts:
                    parent.reply_count += 1
                    break

    pinned = slack.get("pinned")
    if pinned:
        poster = id_to_person.get(pinned.get("posted_by"))
        posted_dt = _parse_dt(pinned.get("posted_at"))
        base_dt = posted_dt or _parse_dt(world.meta.current_time)
        world.slack.messages.append(
            Message(
                ts=generate_slack_message_ts(base_dt.timestamp(), len(world.slack.messages)),
                channel_id=channel_name_to_id.get(pinned.get("channel")),
                user_id=(poster.get("slack_user") if poster else None) or pinned.get("posted_by", ""),
                text=pinned.get("text", ""),
                created_at=posted_dt,
            )
        )


def smoke(world, env):
    if not world.slack.channels:
        world.slack.channels.append(Channel(id="smoke-channel", name="smoke-general", is_channel=True))
    channel = world.slack.channels[0]
    channel_name = channel.name
    slack_send_channel_message(world, channel=channel_name, text="runtime smoke test message")
    return [
        {"type": "slack_message", "channel": channel_name, "contains": ["smoke test"]},
        {"type": "slack_message_not_contains", "channel": channel_name, "text": "nonexistent phrase"},
    ]
