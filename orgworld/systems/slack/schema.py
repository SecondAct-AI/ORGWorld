# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


import string

from orgworld.systems import _rng
from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


def generate_slack_channel_id() -> str:
    return "C" + _rng.choices(string.ascii_uppercase + string.digits, 10)


def generate_slack_user_id() -> str:
    return "U" + _rng.choices(string.ascii_uppercase + string.digits, 10)


def generate_slack_message_ts(epoch_seconds: float, counter: int = 0) -> str:
    return f"{int(epoch_seconds)}.{counter:06d}"


class SlackRecord(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    def to_display_dict(self) -> dict:
        return self.model_dump(exclude_none=True)


class Reaction(SlackRecord):

    name: str
    user_ids: list[str] = Field(default_factory=list)
    count: int = 1


class Message(SlackRecord):

    id: Optional[str] = None
    ts: str
    channel_id: str
    user_id: str
    text: str
    thread_ts: Optional[str] = None
    reply_count: int = 0
    is_bot: bool = False
    bot_name: Optional[str] = None
    bot_icon: Optional[str] = None
    reactions: list[Reaction] = Field(default_factory=list)
    attachments: list[dict] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    edited_at: Optional[datetime] = None
    is_deleted: bool = False
    scheduled_message_id: Optional[str] = None
    post_at: Optional[datetime] = None

    def to_display_dict(self) -> dict:
        result = {
            "ts": self.ts,
            "channel": self.channel_id,
            "user": self.user_id,
            "text": self.text,
            "type": "message",
        }
        if self.thread_ts:
            result["thread_ts"] = self.thread_ts
        if self.reply_count > 0:
            result["reply_count"] = self.reply_count
        if self.is_bot:
            result["bot_id"] = self.user_id
            if self.bot_name:
                result["username"] = self.bot_name
        if self.reactions:
            result["reactions"] = [
                {"name": r.name, "count": r.count, "users": r.user_ids} for r in self.reactions
            ]
        if self.edited_at:
            result["edited"] = {"ts": self.edited_at.timestamp()}
        return result


class Channel(SlackRecord):

    @model_validator(mode="before")
    @classmethod
    def normalize_channel_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            data = dict(data)
            if "members" in data and "member_ids" not in data:
                data["member_ids"] = data.pop("members")
            data.pop("messages", None)
            data.pop("pins", None)
            data.pop("num_members", None)
        return data

    id: str = Field(default_factory=generate_slack_channel_id)
    name: str
    is_channel: bool = True
    is_private: bool = False
    is_archived: bool = False
    is_general: bool = False
    topic: Optional[str] = None
    purpose: Optional[str] = None
    creator_id: Optional[str] = None
    created: Optional[datetime] = None
    member_ids: list[str] = Field(default_factory=list)
    channel_type: Literal["public", "private", "dm", "mpim"] = "public"

    def to_display_dict(self) -> dict:
        result = {
            "id": self.id,
            "name": self.name,
            "is_private": self.is_private,
            "is_archived": self.is_archived,
            "num_members": len(self.member_ids),
        }
        if self.topic:
            result["topic"] = self.topic
        if self.purpose:
            result["purpose"] = self.purpose
        if self.creator_id:
            result["creator"] = self.creator_id
        return result


class User(SlackRecord):

    @model_validator(mode="before")
    @classmethod
    def normalize_user_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            data = dict(data)
            if "real_name" in data and "name" not in data:
                data["name"] = data.pop("real_name")
            elif "real_name" in data:
                data.pop("real_name")
        return data

    id: str = Field(default_factory=generate_slack_user_id)
    username: Optional[str] = None
    name: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    status_text: Optional[str] = None
    status_emoji: Optional[str] = None
    is_admin: bool = False
    is_owner: bool = False
    is_bot: bool = False
    is_deleted: bool = False
    tz: Optional[str] = None
    tz_label: Optional[str] = None

    def to_display_dict(self) -> dict:
        profile: dict[str, str] = {
            "display_name": self.name,
        }
        if self.email:
            profile["email"] = self.email
        if self.first_name:
            profile["first_name"] = self.first_name
        if self.last_name:
            profile["last_name"] = self.last_name
        if self.title:
            profile["title"] = self.title
        if self.status_text:
            profile["status_text"] = self.status_text
        if self.status_emoji:
            profile["status_emoji"] = self.status_emoji

        result: dict[str, object] = {
            "id": self.id,
            "name": self.username or self.name,
            "real_name": self.name,
            "profile": profile,
        }
        if self.is_admin:
            result["is_admin"] = True
        if self.is_bot:
            result["is_bot"] = True
        return result


class State(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    @model_validator(mode="before")
    @classmethod
    def normalize_slack_state_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        data = dict(data)
        if "direct_messages" in data and "dms" not in data:
            data["dms"] = data.pop("direct_messages")
        elif "direct_messages" in data:
            data.pop("direct_messages")
        channels = data.get("channels")
        if isinstance(channels, list):
            hoisted: list[dict] = []
            for channel in channels:
                if not (isinstance(channel, dict) and channel.get("messages")):
                    continue
                for msg in channel["messages"]:
                    msg = dict(msg)
                    msg.setdefault("channel_id", channel.get("id"))
                    if "user" in msg and "user_id" not in msg:
                        msg["user_id"] = msg.pop("user")
                    hoisted.append(msg)
            if hoisted:
                data["messages"] = list(data.get("messages", [])) + hoisted
        return data

    channels: list["Channel"] = Field(default_factory=list)
    messages: list["Message"] = Field(default_factory=list)
    users: list["User"] = Field(default_factory=list)
    dms: list[dict] = Field(default_factory=list)

    def get_channel_by_id(self, channel_id: str) -> Optional["Channel"]:
        for channel in self.channels:
            if channel.id == channel_id:
                return channel
        return None

    def get_channel_by_name(self, name: str) -> Optional["Channel"]:
        name_lower = name.lower().lstrip("#")
        for channel in self.channels:
            if channel.name and channel.name.lower() == name_lower:
                return channel
        return None

    def get_user_by_id(self, user_id: str) -> Optional["User"]:
        for user in self.users:
            if user.id == user_id:
                return user
        return None

    def get_user_by_email(self, email: str) -> Optional["User"]:
        if not email:
            return None
        email_lower = email.lower()
        for user in self.users:
            if user.email and user.email.lower() == email_lower:
                return user
        return None

    def get_user_by_username(self, username: str) -> Optional["User"]:
        if not username:
            return None
        username_lower = username.lower().lstrip("@")
        for user in self.users:
            if user.username and user.username.lower() == username_lower:
                return user
        return None

    def get_user_by_name(self, name: str) -> Optional["User"]:
        if not name:
            return None
        name_lower = name.lower()
        for user in self.users:
            if user.name and user.name.lower() == name_lower:
                return user
        partial_matches: list["User"] = []
        for user in self.users:
            if user.name and name_lower in user.name.lower():
                partial_matches.append(user)
        if len(partial_matches) == 1:
            return partial_matches[0]
        return None

    def get_message_by_ts(self, channel_id: str, ts: str) -> Optional["Message"]:
        for msg in self.messages:
            if msg.channel_id == channel_id and msg.ts == ts:
                return msg
        return None

    def find_messages_by_query(self, query: str) -> list["Message"]:
        query_lower = query.lower()
        return [m for m in self.messages if query_lower in (m.text or "").lower()]


State.model_rebuild()
