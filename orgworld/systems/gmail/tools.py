# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
from datetime import datetime
from typing import Optional

from .schema import Label, Message, generate_gmail_id


def _now_ms(world) -> int:
    ts = world.meta.current_time
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return int(dt.timestamp() * 1000)




def gmail_send_email(
    world,
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    from_: Optional[str] = None,
    from_name: Optional[str] = None,
    reply_to: Optional[str] = None,
    body_type: Optional[str] = "plain",
    signature: Optional[str] = None,
    label_ids: Optional[str] = None,
    file: Optional[str] = None,
) -> str:
    """Send an email via Gmail (composes and delivers immediately)."""
    to_list = [addr.strip() for addr in to.split(",") if addr.strip()]
    cc_list = [addr.strip() for addr in (cc or "").split(",") if addr.strip()]
    bcc_list = [addr.strip() for addr in (bcc or "").split(",") if addr.strip()]

    full_body = body
    if signature:
        full_body = f"{body}\n\n{signature}"

    if body_type == "html":
        body_plain = None
        body_html = full_body
    else:
        body_plain = full_body
        body_html = f"<html><body>{full_body}</body></html>"

    labels = [Label.SENT]
    if label_ids:
        labels.extend([lbl.strip() for lbl in label_ids.split(",") if lbl.strip()])

    now = _now_ms(world)
    message = Message(
        id=generate_gmail_id(),
        thread_id=generate_gmail_id(),
        from_=from_ or "user@gmail.com",
        from_name=from_name,
        to=to_list,
        cc=cc_list,
        bcc=bcc_list,
        subject=subject,
        body_plain=body_plain,
        body_html=body_html,
        snippet=body[:100] if body else "",
        label_ids=labels,
        is_read=True,
        reply_to=reply_to,
        has_attachments=file is not None,
        date=now,
        internal_date=now,
    )

    world.gmail.messages.append(message)
    return json.dumps({"success": True, "message": message.to_display_dict()})


def gmail_reply_to_email(
    world,
    thread_id: Optional[str] = None,
    body: Optional[str] = None,
    message_id: Optional[str] = None,
    to: Optional[str] = None,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    from_: Optional[str] = None,
    from_name: Optional[str] = None,
    reply_to: Optional[str] = None,
    subject: Optional[str] = None,
    body_type: Optional[str] = "plain",
    signature: Optional[str] = None,
    label_ids: Optional[str] = None,
    file: Optional[str] = None,
) -> str:
    """Reply to an existing email thread."""
    thread_id = thread_id or message_id or ""
    body = body or ""

    original = None
    for msg in world.gmail.messages:
        if msg.thread_id == thread_id:
            original = msg
            break
    if original is None:
        for msg in world.gmail.messages:
            if msg.id == thread_id:
                original = msg
                break
    if original is None:
        return json.dumps({"error": f"Thread with id '{thread_id}' not found"})

    if to:
        to_list = [addr.strip() for addr in to.split(",") if addr.strip()]
    else:
        others = [m for m in world.gmail.messages
                  if m.thread_id == original.thread_id
                  and "SENT" not in [str(l) for l in (m.label_ids or [])]]
        if others:
            to_list = [max(others, key=lambda m: m.internal_date or 0).from_]
        else:
            to_list = list(original.to)

    cc_list = [addr.strip() for addr in (cc or "").split(",") if addr.strip()]
    bcc_list = [addr.strip() for addr in (bcc or "").split(",") if addr.strip()]

    full_body = body
    if signature:
        full_body = f"{body}\n\n{signature}"

    if body_type == "html":
        body_plain = None
        body_html = full_body
    else:
        body_plain = full_body
        body_html = f"<html><body>{full_body}</body></html>"

    reply_subject = subject
    if not reply_subject:
        reply_subject = f"Re: {original.subject}" if original.subject else "Re:"

    labels = [Label.SENT]
    if label_ids:
        labels.extend([lbl.strip() for lbl in label_ids.split(",") if lbl.strip()])

    now = _now_ms(world)
    reply = Message(
        id=generate_gmail_id(),
        thread_id=original.thread_id,
        from_=from_ or "user@gmail.com",
        from_name=from_name,
        to=to_list,
        cc=cc_list,
        bcc=bcc_list,
        subject=reply_subject,
        body_plain=body_plain,
        body_html=body_html,
        snippet=body[:100] if body else "",
        label_ids=labels,
        is_read=True,
        reply_to=reply_to,
        has_attachments=file is not None,
        date=now,
        internal_date=now,
    )

    world.gmail.messages.append(reply)
    return json.dumps({"success": True, "message": reply.to_display_dict()})


def gmail_find_email(
    world,
    query: str = "",
    id: Optional[str] = None,
    label: Optional[str] = None,
    max_results: Optional[int] = 10,
    include_spam_trash: Optional[bool] = False,
    format: Optional[str] = "full",
) -> str:
    """Search for emails using Gmail search operators."""
    if id:
        msg = next((m for m in world.gmail.messages if m.id == id), None)
        if msg:
            if format == "minimal":
                messages = [{"id": msg.id, "thread_id": msg.thread_id}]
            elif format == "metadata":
                messages = [
                    {
                        "id": msg.id,
                        "thread_id": msg.thread_id,
                        "label_ids": msg.label_ids,
                        "snippet": msg.snippet,
                        "subject": msg.subject,
                        "from": msg.from_,
                        "to": msg.to,
                        "date": msg.date,
                    }
                ]
            else:
                messages = [msg.to_display_dict()]
            return json.dumps({"success": True, "messages": messages, "result_count": 1})
        return json.dumps({"success": True, "messages": [], "result_count": 0})

    results = list(world.gmail.messages)

    if label:
        label_upper = label.upper()
        results = [
            m for m in results if label_upper in [lid.upper() for lid in (m.label_ids or [])]
        ]

    if query and query.strip() != "*":
        query_lower = (
            query.lower()
            .strip()
            .replace("(", " ")
            .replace(")", " ")
            .replace('"', " ")
            .replace("'", " ")
        )
        filtered = []
        for m in results:
            parts = query_lower.split()
            or_groups: list[list[str]] = [[]]
            for part in parts:
                if part == "or":
                    or_groups.append([])
                else:
                    or_groups[-1].append(part)

            any_group_matched = False
            for group in or_groups:
                group_match = True
                for part in group:
                    if part.startswith("from:"):
                        val = part[5:]
                        if (
                            val not in (m.from_ or "").lower()
                            and val not in (m.from_name or "").lower()
                        ):
                            group_match = False
                    elif part.startswith("to:"):
                        val = part[3:]
                        if not any(val in t.lower() for t in (m.to or [])):
                            group_match = False
                    elif part.startswith("subject:"):
                        val = part[8:]
                        if val not in (m.subject or "").lower():
                            group_match = False
                    elif part.startswith("label:"):
                        val = part[6:].upper()
                        if val not in [lid.upper() for lid in (m.label_ids or [])]:
                            group_match = False
                    elif part == "is:unread":
                        if m.is_read:
                            group_match = False
                    elif part == "is:read":
                        if not m.is_read:
                            group_match = False
                    elif part == "is:starred":
                        if not m.is_starred:
                            group_match = False
                    elif part == "has:attachment":
                        if not m.has_attachments:
                            group_match = False
                    elif part.startswith("rfc822msgid:"):
                        val = part[12:]
                        if val != (m.id or "").lower():
                            group_match = False
                    elif ":" in part:
                        pass
                    else:
                        term = part
                        found = False
                        if term in (m.subject or "").lower():
                            found = True
                        if term in (m.body_plain or "").lower():
                            found = True
                        if term in (m.snippet or "").lower():
                            found = True
                        if term in (m.from_ or "").lower():
                            found = True
                        if term in (m.from_name or "").lower():
                            found = True
                        if not found:
                            group_match = False
                if group_match:
                    any_group_matched = True
                    break
            if any_group_matched:
                filtered.append(m)
        results = filtered

    limit = max_results or 10
    total_matched = len(results)
    results = results[:limit]

    if format == "minimal":
        messages = [{"id": m.id, "thread_id": m.thread_id} for m in results]
    elif format == "metadata":
        messages = [
            {
                "id": m.id,
                "thread_id": m.thread_id,
                "label_ids": m.label_ids,
                "snippet": m.snippet,
                "subject": m.subject,
                "from": m.from_,
                "to": m.to,
                "date": m.date,
            }
            for m in results
        ]
    else:
        messages = [m.to_display_dict() for m in results]

    return json.dumps(
        {
            "success": True,
            "messages": messages,
            "result_count": len(results),
            "total_matched": total_matched,
            "has_more": total_matched > len(results),
        }
    )


def gmail_list_emails(
    world,
    query: str = "",
    label: Optional[str] = None,
    max_results: Optional[int] = 10,
    include_spam_trash: Optional[bool] = False,
    format: Optional[str] = "full",
) -> str:
    """Alias for `gmail_find_email`."""
    return gmail_find_email(
        world=world,
        query=query,
        label=label,
        max_results=max_results,
        include_spam_trash=include_spam_trash,
        format=format,
    )


def gmail_get_email_by_id(
    world,
    message_id: str,
    format: Optional[str] = "full",
) -> str:
    """Get a specific email by its message ID."""
    for message in world.gmail.messages:
        if message.id == message_id:
            if format == "minimal":
                return json.dumps(
                    {
                        "success": True,
                        "message": {"id": message.id, "thread_id": message.thread_id},
                    }
                )
            elif format == "metadata":
                return json.dumps(
                    {
                        "success": True,
                        "message": {
                            "id": message.id,
                            "thread_id": message.thread_id,
                            "label_ids": message.label_ids,
                            "snippet": message.snippet,
                            "subject": message.subject,
                            "from": message.from_,
                            "to": message.to,
                            "date": message.date,
                        },
                    }
                )
            else:
                return json.dumps(
                    {
                        "success": True,
                        "message": message.to_display_dict(),
                    }
                )

    return json.dumps({"success": False, "error": f"Message with id '{message_id}' not found"})




def gmail_add_label_to_email(
    world,
    message_id: str,
    new_label_ids: Optional[str] = None,
    label: Optional[str] = None,
    label_name: Optional[str] = None,
    label_id: Optional[str] = None,
    mark_as_read: Optional[bool] = False,
) -> str:
    """Add label(s) to an email message."""
    new_label_ids = new_label_ids or label or label_name or label_id or ""
    message = world.gmail.get_message_by_id(message_id)
    if message is None:
        return json.dumps({"error": f"Message with id '{message_id}' not found"})

    labels_to_add = [lbl.strip() for lbl in new_label_ids.split(",") if lbl.strip()]
    for lid in labels_to_add:
        if lid not in message.label_ids:
            message.label_ids.append(lid)

    if mark_as_read:
        message.is_read = True
        if "UNREAD" in message.label_ids:
            message.label_ids.remove("UNREAD")

    return json.dumps({"success": True, "message": message.to_display_dict()})




def gmail_get_threads(
    world,
    label_ids: Optional[str] = None,
    max_results: Optional[int] = 10,
) -> str:
    """Get email threads, optionally filtered by label, most recent first."""
    by_thread: dict[str, list] = {}
    for message in world.gmail.messages:
        if label_ids:
            if label_ids not in message.label_ids:
                continue
        by_thread.setdefault(message.thread_id, []).append(message)

    ordered = sorted(by_thread.items(),
                     key=lambda kv: max((m.internal_date or m.date or 0) for m in kv[1]),
                     reverse=True)

    threads = []
    for thread_id, thread_messages in ordered[: max_results or 10]:
        if thread_messages:
            latest = max(thread_messages, key=lambda m: (m.internal_date or m.date or 0))
            threads.append(
                {
                    "id": thread_id,
                    "snippet": latest.snippet,
                    "subject": latest.subject,
                    "message_count": len(thread_messages),
                    "messages": [
                        {"id": m.id, "from": m.from_, "subject": m.subject} for m in thread_messages
                    ],
                }
            )

    return json.dumps(
        {
            "success": True,
            "threads": threads,
            "result_count": len(threads),
        }
    )


def gmail_get_thread(
    world,
    label_ids: Optional[str] = None,
) -> str:
    """Get the most recent email thread (conversation), optionally filtered by label."""
    thread_messages_map: dict[str, list] = {}
    for message in world.gmail.messages:
        if label_ids:
            if label_ids not in message.label_ids:
                continue
        if message.thread_id not in thread_messages_map:
            thread_messages_map[message.thread_id] = []
        thread_messages_map[message.thread_id].append(message)

    if not thread_messages_map:
        return json.dumps({"success": True, "thread": None})

    latest_thread_id = None
    latest_date = None
    for thread_id, messages in thread_messages_map.items():
        for m in messages:
            if latest_date is None or (m.date and m.date > latest_date):
                latest_date = m.date
                latest_thread_id = thread_id

    if latest_thread_id is None:
        latest_thread_id = list(thread_messages_map.keys())[0]

    thread_messages = thread_messages_map[latest_thread_id]
    latest = thread_messages[-1]

    thread = {
        "id": latest_thread_id,
        "snippet": latest.snippet,
        "subject": latest.subject,
        "message_count": len(thread_messages),
        "messages": [m.to_display_dict() for m in thread_messages],
    }

    return json.dumps({"success": True, "thread": thread})




def _guess_mime_type(filename: str) -> str:
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    mime_types = {
        "pdf": "application/pdf",
        "doc": "application/msword",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "xls": "application/vnd.ms-excel",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "gif": "image/gif",
        "txt": "text/plain",
        "csv": "text/csv",
        "zip": "application/zip",
    }
    return mime_types.get(ext, "application/octet-stream")


def gmail_get_attachment(
    world,
    message_id: str,
    attachment_filename: str,
    attachment_size: Optional[int] = None,
) -> str:
    """Get an attachment from an email message by filename."""
    message = world.gmail.get_message_by_id(message_id)
    if message is None:
        return json.dumps({"error": f"Message with id '{message_id}' not found"})

    if not message.has_attachments:
        return json.dumps({"error": f"Message '{message_id}' has no attachments"})

    matches = [
        a for a in world.gmail.attachments
        if a.message_id == message_id and a.filename == attachment_filename
    ]
    if not matches:
        return json.dumps({"error":
                           f"Message '{message_id}' has no attachment named '{attachment_filename}'"})

    found = matches[0]
    attachment = {
        "filename": found.filename,
        "message_id": message_id,
        "mime_type": found.mime_type or _guess_mime_type(found.filename),
        "size": attachment_size or found.size or 1024,
        "data": f"[Binary data for {found.filename}]",
    }

    return json.dumps({"success": True, "attachment": attachment})


REQUIRED = {
    "gmail_reply_to_email": [("thread_id", "message_id"), ("body",)],
}

TOOLS = {
    "gmail_send_email": gmail_send_email,
    "gmail_reply_to_email": gmail_reply_to_email,
    "gmail_find_email": gmail_find_email,
    "gmail_list_emails": gmail_list_emails,
    "gmail_get_email_by_id": gmail_get_email_by_id,
    "gmail_add_label_to_email": gmail_add_label_to_email,
    "gmail_get_threads": gmail_get_threads,
    "gmail_get_thread": gmail_get_thread,
    "gmail_get_attachment": gmail_get_attachment,
}
