# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import json
from typing import Literal, Optional

from .schema import Message, generate_slack_message_ts


def _now(world):
    from datetime import datetime

    return datetime.fromisoformat(world.meta.current_time.replace("Z", "+00:00"))




def slack_get_conversation(world, channel: str) -> str:
    """
    Get information about a Slack conversation (channel).

    Args:
        channel: Channel ID or name.

    Returns:
        JSON string with channel information.
    """
    ch = world.slack.get_channel_by_id(channel)
    if ch is None:
        ch = world.slack.get_channel_by_name(channel)
    if ch is None:
        return json.dumps({"success": False, "error": f"Channel '{channel}' not found"})

    return json.dumps(
        {
            "success": True,
            "channel": ch.to_display_dict(),
        }
    )


def slack_get_conversation_members(world, channel: str) -> str:
    """
    Get members of a Slack conversation (channel).

    Args:
        channel: Channel ID or name.

    Returns:
        JSON string with member IDs.
    """
    ch = world.slack.get_channel_by_id(channel)
    if ch is None:
        ch = world.slack.get_channel_by_name(channel)
    if ch is None:
        return json.dumps({"success": False, "error": f"Channel '{channel}' not found"})

    return json.dumps(
        {
            "success": True,
            "channel": ch.id,
            "members": ch.member_ids,
            "response_metadata": {"next_cursor": ""},
        }
    )


def slack_list_channels(world) -> str:
    """
    List all channels available to the user.

    Returns:
        JSON string with list of channels.
    """
    channels = []
    for ch in world.slack.channels:
        if not ch.is_archived:
            channels.append(
                {
                    "id": ch.id,
                    "name": ch.name,
                    "is_private": ch.is_private,
                    "is_archived": ch.is_archived,
                    "topic": ch.topic,
                }
            )

    return json.dumps(
        {
            "success": True,
            "channels": channels,
            "total": len(channels),
        }
    )




def slack_send_channel_message(
    world,
    channel: Optional[str] = None,
    text: Optional[str] = None,
    message: Optional[str] = None,
    channel_name: Optional[str] = None,
    add_app_to_channel: bool = True,
    as_bot: bool = True,
    username: Optional[str] = None,
    icon: Optional[str] = None,
    add_edit_link: bool = True,
    image_url: Optional[str] = None,
    unfurl: bool = True,
    link_names: bool = True,
    post_at: Optional[str] = None,
    thread_ts: Optional[str] = None,
    reply_broadcast: bool = False,
) -> str:
    """
    Send a message to a Slack channel. Also used for thread replies (pass thread_ts). To notify a person, put a real mention tag `<@USER_ID>` in the text, using their Slack user ID (look it up with slack_find_user_by_email or slack_get_conversation_members); writing their name or @Name is plain text and notifies nobody.

    Args:
        channel: Channel ID or name.
        text: Message text.
        add_app_to_channel: Whether to auto-add Zapier app to channel (default True).
        as_bot: Whether to send as a bot (default True).
        username: Bot name to use (if sending as bot).
        icon: Bot icon (URL or emoji like :robot_face:).
        add_edit_link: Whether to include link to this Zap (default True).
        image_url: URL of image to attach.
        unfurl: Whether to auto-expand links (default True).
        link_names: Find and link user groups. No longer supports linking individual users;
            use the <@user_id> syntax in the message text instead (default True).
        post_at: Schedule message for later (ISO datetime).
        thread_ts: Parent message timestamp if replying to a thread.
        reply_broadcast: Also send thread reply to channel (default False).

    Returns:
        JSON string with sent message details.
    """
    text = text or message or ""
    channel = channel or channel_name or ""
    ch = world.slack.get_channel_by_id(channel)
    if ch is None:
        ch = world.slack.get_channel_by_name(channel)
    if ch is None:
        return json.dumps({"success": False, "error": f"Channel '{channel}' not found"})

    if ch.is_archived:
        return json.dumps({"success": False, "error": "Cannot post to archived channel"})

    msg = Message(
        ts=generate_slack_message_ts(_now(world).timestamp(), len(world.slack.messages)),
        channel_id=ch.id,
        user_id="U_ASSISTANT",
        text=text,
        is_bot=False,
        bot_name=None,
        thread_ts=thread_ts,
        created_at=_now(world),
    )

    world.slack.messages.append(msg)

    if thread_ts:
        parent = world.slack.get_message_by_ts(ch.id, thread_ts)
        if parent:
            parent.reply_count += 1

    return json.dumps(
        {
            "success": True,
            "message": msg.to_display_dict(),
            "ts": msg.ts,
            "channel": ch.id,
        }
    )




def slack_find_message(
    world,
    query: str,
    sort_by: Literal["score", "timestamp"] = "score",
    sort_dir: Literal["asc", "desc"] = "desc",
) -> str:
    """
    Find a Slack message using search.

    Args:
        query: Search query.
        sort_by: Sort by "score" (match strength) or "timestamp" (date).
        sort_dir: Sort direction "asc" or "desc".

    Returns:
        JSON string with matching messages.
    """
    matches = world.slack.find_messages_by_query(query)

    matches = [m for m in matches if not m.is_deleted]

    if sort_by == "timestamp":
        matches.sort(key=lambda m: m.ts, reverse=(sort_dir == "desc"))

    if not matches:
        return json.dumps({"success": False, "error": f"No messages found matching '{query}'"})

    first_match = matches[0]
    return json.dumps(
        {
            "success": True,
            "message": first_match.to_display_dict(),
            "total_count": len(matches),
        }
    )


def slack_get_message(world, channel: str, latest: str) -> str:
    """
    Get a specific Slack message by its ID (timestamp).

    Args:
        channel: Channel ID.
        latest: Message timestamp (ts).

    Returns:
        JSON string with message details.
    """
    msg = world.slack.get_message_by_ts(channel, latest)
    if msg is None:
        return json.dumps(
            {"success": False, "error": f"Message '{latest}' not found in channel '{channel}'"}
        )

    if msg.is_deleted:
        return json.dumps({"success": False, "error": "Message has been deleted"})

    return json.dumps(
        {
            "success": True,
            "message": msg.to_display_dict(),
        }
    )


def slack_get_message_reactions(world, channel: str, timestamp: str) -> str:
    """
    Get reactions on a Slack message.

    Args:
        channel: Channel ID.
        timestamp: Message timestamp (ts).

    Returns:
        JSON string with message and reactions.
    """
    msg = world.slack.get_message_by_ts(channel, timestamp)
    if msg is None:
        return json.dumps(
            {"success": False, "error": f"Message '{timestamp}' not found in channel '{channel}'"}
        )

    return json.dumps(
        {
            "success": True,
            "message": msg.to_display_dict(),
            "reactions": [
                {"name": r.name, "count": r.count, "users": r.user_ids} for r in msg.reactions
            ],
        }
    )


def slack_list_channel_messages(
    world,
    channel: str,
    limit: int = 20,
    include_deleted: bool = False,
) -> str:
    """
    List messages in a Slack channel.

    Args:
        channel: Channel ID or name.
        limit: Max number of messages to return (most recent first).
        include_deleted: Whether to include deleted messages.
    """
    ch = world.slack.get_channel_by_id(channel) or world.slack.get_channel_by_name(channel)
    if ch is None:
        return json.dumps({"success": False, "error": f"Channel '{channel}' not found"})

    msgs = [m for m in world.slack.messages if m.channel_id == ch.id and not m.thread_ts]
    if not include_deleted:
        msgs = [m for m in msgs if not m.is_deleted]

    msgs.sort(key=lambda m: m.ts, reverse=True)
    msgs = msgs[: max(0, int(limit))]

    return json.dumps(
        {
            "success": True,
            "channel": ch.id,
            "messages": [m.to_display_dict() for m in msgs],
            "count": len(msgs),
        }
    )


def slack_get_thread_replies(world, channel: str, thread_ts: str, limit: int = 50) -> str:
    """
    List replies for a thread in a channel.

    Args:
        channel: Channel ID or name.
        thread_ts: Parent message timestamp (ts).
        limit: Max number of replies to return.
    """
    ch = world.slack.get_channel_by_id(channel) or world.slack.get_channel_by_name(channel)
    if ch is None:
        return json.dumps({"success": False, "error": f"Channel '{channel}' not found"})

    replies = [
        m for m in world.slack.messages if m.channel_id == ch.id and (m.thread_ts == thread_ts)
    ]
    replies = [m for m in replies if not m.is_deleted]
    replies.sort(key=lambda m: m.ts, reverse=False)
    replies = replies[: max(0, int(limit))]
    return json.dumps(
        {
            "success": True,
            "channel": ch.id,
            "thread_ts": thread_ts,
            "messages": [m.to_display_dict() for m in replies],
        }
    )




def slack_find_user_by_email(world, email: str) -> str:
    """
    Find a Slack user by email.

    Args:
        email: User's email address.

    Returns:
        JSON string with user details.
    """
    user = world.slack.get_user_by_email(email)
    if user is None:
        return json.dumps({"success": False, "error": f"User with email '{email}' not found"})

    return json.dumps(
        {
            "success": True,
            "user": user.to_display_dict(),
        }
    )


def slack_find_user_by_id(world, id: str) -> str:
    """
    Find a Slack user by ID.

    Args:
        id: User's Slack ID.

    Returns:
        JSON string with user details.
    """
    user = world.slack.get_user_by_id(id)
    if user is None:
        return json.dumps({"success": False, "error": f"User with ID '{id}' not found"})

    return json.dumps(
        {
            "success": True,
            "user": user.to_display_dict(),
        }
    )


def slack_find_user_by_name(
    world,
    full_name: Optional[str] = None,
    name: Optional[str] = None,
    query: Optional[str] = None,
) -> str:
    """
    Find a Slack user by their full/display name.

    Args:
        full_name: User's full name.
        name: Alias for full_name.
        query: Alias for full_name.

    Returns:
        JSON string with user details.
    """
    full_name = full_name or name or query or ""
    user = world.slack.get_user_by_name(full_name)
    if user is None:
        return json.dumps({"success": False, "error": f"User with name '{full_name}' not found"})

    return json.dumps(
        {
            "success": True,
            "user": user.to_display_dict(),
        }
    )


def slack_find_user_by_username(world, username: str) -> str:
    """
    Find a Slack user by username.

    Args:
        username: User's Slack username (with or without @).

    Returns:
        JSON string with user details.
    """
    user = world.slack.get_user_by_username(username)
    if user is None:
        return json.dumps(
            {"success": False, "error": f"User with username '{username}' not found"}
        )

    return json.dumps(
        {
            "success": True,
            "user": user.to_display_dict(),
        }
    )


def slack_find_user(world, identifier: str) -> str:
    """
    Find a Slack user by a flexible identifier (ID, email, username, or display name).

    Some tasks refer to a generic `slack_find_user`; this keeps backward compatibility.
    """
    user = (
        world.slack.get_user_by_id(identifier)
        or world.slack.get_user_by_email(identifier)
        or world.slack.get_user_by_username(identifier)
        or world.slack.get_user_by_name(identifier)
    )
    if user is None:
        return json.dumps({"success": False, "error": f"User '{identifier}' not found"})

    return json.dumps({"success": True, "user": user.to_display_dict()})


REQUIRED = {
    "slack_send_channel_message": [("channel", "channel_name"), ("text", "message")],
}

TOOLS = {
    "slack_get_conversation": slack_get_conversation,
    "slack_get_conversation_members": slack_get_conversation_members,
    "slack_list_channels": slack_list_channels,
    "slack_send_channel_message": slack_send_channel_message,
    "slack_find_message": slack_find_message,
    "slack_get_message": slack_get_message,
    "slack_get_message_reactions": slack_get_message_reactions,
    "slack_list_channel_messages": slack_list_channel_messages,
    "slack_get_thread_replies": slack_get_thread_replies,
    "slack_find_user_by_email": slack_find_user_by_email,
    "slack_find_user_by_id": slack_find_user_by_id,
    "slack_find_user_by_name": slack_find_user_by_name,
    "slack_find_user_by_username": slack_find_user_by_username,
    "slack_find_user": slack_find_user,
}
