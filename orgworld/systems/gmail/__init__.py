# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from .schema import State
from .tools import TOOLS, REQUIRED
from . import assertions


def load(world, env):
    from .schema import Attachment, Draft, Label, Message, get_default_labels

    gmail_env = ((env or {}).get("world") or {}).get("gmail")

    labels = list(get_default_labels())
    messages: list[Message] = []
    drafts: list[Draft] = []
    attachments: list[Attachment] = []

    if isinstance(gmail_env, dict):
        _MODEL_FIELDS = {
            "messages": (Message, {"id", "thread_id", "from_", "from", "from_name", "to", "cc",
                                    "bcc", "reply_to", "in_reply_to", "subject", "body_plain",
                                    "body", "body_html", "snippet", "label_ids", "labels",
                                    "attachment_ids", "attachment_filenames", "is_read",
                                    "is_starred", "has_attachments",
                                    "date", "internal_date", "size_estimate"}),
        }
        raw_messages = gmail_env.get("messages") or gmail_env.get("emails") or []
        for rec in raw_messages:
            if isinstance(rec, dict):
                messages.append(Message(**{k: v for k, v in rec.items() if k in _MODEL_FIELDS["messages"][1]}))

        for rec in gmail_env.get("labels") or []:
            if isinstance(rec, dict):
                labels.append(Label(**rec))

        for rec in gmail_env.get("drafts") or []:
            if isinstance(rec, dict) and "message_id" in rec:
                drafts.append(Draft(**rec))

        for rec in gmail_env.get("attachments") or []:
            if isinstance(rec, dict) and {"message_id", "filename"} <= rec.keys():
                attachments.append(Attachment(**rec))

    world.gmail.labels = labels
    world.gmail.messages = messages
    world.gmail.drafts = drafts
    world.gmail.attachments = attachments


def smoke(world, env):
    result = TOOLS["gmail_send_email"](
        world,
        to="smoke-check@example.com",
        subject="Smoke test",
        body="This is a smoke-test email sent by runtime.check.",
    )
    import json

    message_id = json.loads(result)["message"]["id"]

    TOOLS["gmail_add_label_to_email"](
        world,
        message_id=message_id,
        new_label_ids="IMPORTANT",
    )

    return [
        {
            "type": "email_sent",
            "to": "smoke-check@example.com",
            "contains": ["smoke-test"],
        },
        {
            "type": "email_not_sent",
            "to": "nobody-else@example.com",
        },
        {
            "type": "email_has_label",
            "email_from": "user@gmail.com",
            "label": "IMPORTANT",
        },
    ]
