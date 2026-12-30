# Copyright 2026 Zapier, Inc.
# SPDX-License-Identifier: MIT
# Contains code from AutomationBench (https://github.com/zapier/AutomationBench), modified for ORGWorld.
# The ORGWorld license does not apply to that code; see licenses/AutomationBench-LICENSE.


from orgworld.systems import _rng
from datetime import datetime
from typing import ClassVar, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def generate_gmail_id() -> str:
    return _rng.hex_id(16)


class GmailRecord(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    id: str = Field(
        default_factory=generate_gmail_id, description="Unique identifier for this Gmail record"
    )

    def to_display_dict(self) -> dict:
        return {"id": self.id}


def _parse_date_to_ms(value: Union[int, str]) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return int(dt.timestamp() * 1000)
    raise ValueError(f"Invalid date format: {value}")


class Message(GmailRecord):

    @model_validator(mode="before")
    @classmethod
    def normalize_message_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            data = dict(data)
            if "from" in data and "from_" not in data:
                data["from_"] = data.pop("from")
            if "body" in data and "body_plain" not in data:
                data["body_plain"] = data.pop("body")
            if "labels" in data and "label_ids" not in data:
                data["label_ids"] = data.pop("labels")
            if "internal_date" not in data and "date" in data:
                data["internal_date"] = data["date"]
        return data

    thread_id: str = Field(
        default_factory=generate_gmail_id, description="Identifier for the conversation thread"
    )

    from_: str = Field(default="user@gmail.com", description="Email address of the sender")
    from_name: Optional[str] = Field(None, description="Friendly display name of the sender")
    to: list[str] = Field(default_factory=list, description="Primary recipient addresses")
    cc: list[str] = Field(default_factory=list, description="Carbon-copy recipient addresses")
    bcc: list[str] = Field(
        default_factory=list, description="Blind carbon-copy recipient addresses"
    )
    reply_to: Optional[str] = Field(None, description="Address replies should be directed to")
    in_reply_to: Optional[str] = Field(None, description="ID of the message this one replies to")

    subject: Optional[str] = Field(None, description="Subject line of the email")
    body_plain: Optional[str] = Field(None, description="Plain-text version of the message body")
    body_html: Optional[str] = Field(None, description="HTML-formatted version of the message body")
    snippet: Optional[str] = Field(None, description="Short preview excerpt of the message")

    label_ids: list[str] = Field(
        default_factory=list, description="Labels currently applied to this message"
    )

    attachment_ids: list[str] = Field(
        default_factory=list, description="IDs of files attached to this message"
    )
    attachment_filenames: list[str] = Field(
        default_factory=list, description="Names of the files attached to this message"
    )

    is_read: bool = Field(default=False, description="Whether the message has been read")
    is_starred: bool = Field(default=False, description="Whether the message is starred")
    has_attachments: bool = Field(
        default=False, description="Whether the message has one or more attachments"
    )

    date: Optional[int] = Field(
        default=None,
        description="Timestamp of when the message was sent or received (ms since epoch)",
    )
    internal_date: Optional[int] = Field(
        default=None,
        description="Internal Gmail timestamp for the message (ms since epoch)",
    )

    @field_validator("date", "internal_date", mode="before")
    @classmethod
    def parse_date(cls, v):
        if v is None:
            return v
        return _parse_date_to_ms(v)

    size_estimate: int = Field(default=1000, description="Approximate message size in bytes")

    def to_display_dict(self) -> dict:
        d = {
            "id": self.id,
            "message_id": self.id,
            "thread_id": self.thread_id,
            "from": self.from_,
            "from_name": self.from_name,
            "to": self.to,
            "cc": self.cc,
            "bcc": self.bcc,
            "in_reply_to": self.in_reply_to,
            "subject": self.subject,
            "body_plain": self.body_plain,
            "body_html": self.body_html,
            "snippet": self.snippet,
            "label_ids": self.label_ids,
            "attachment_ids": self.attachment_ids,
            "attachment_filenames": self.attachment_filenames,
            "date": self.date,
            "internal_date": self.internal_date,
            "is_read": self.is_read,
            "is_starred": self.is_starred,
            "has_attachments": self.has_attachments,
            "size_estimate": self.size_estimate,
        }
        return {k: v for k, v in d.items() if v is not None}


class Label(GmailRecord):

    name: str = Field(..., description="Human-readable name of the label")
    label_type: str = Field(
        default="user", description="Whether the label is a 'system' or 'user' label"
    )
    message_list_visibility: str = Field(
        default="show", description="Controls whether labeled messages appear in the message list"
    )
    label_list_visibility: str = Field(
        default="labelShow", description="Controls whether this label appears in the label list"
    )
    background_color: Optional[str] = Field(
        None, description="Hex color code for the label background"
    )
    text_color: Optional[str] = Field(None, description="Hex color code for the label text")
    messages_total: int = Field(default=0, description="Number of messages carrying this label")
    messages_unread: int = Field(
        default=0, description="Number of unread messages carrying this label"
    )

    INBOX: ClassVar[str] = "INBOX"
    SENT: ClassVar[str] = "SENT"
    DRAFT: ClassVar[str] = "DRAFT"
    TRASH: ClassVar[str] = "TRASH"
    SPAM: ClassVar[str] = "SPAM"
    STARRED: ClassVar[str] = "STARRED"
    IMPORTANT: ClassVar[str] = "IMPORTANT"
    UNREAD: ClassVar[str] = "UNREAD"
    CATEGORY_PERSONAL: ClassVar[str] = "CATEGORY_PERSONAL"
    CATEGORY_SOCIAL: ClassVar[str] = "CATEGORY_SOCIAL"
    CATEGORY_PROMOTIONS: ClassVar[str] = "CATEGORY_PROMOTIONS"
    CATEGORY_UPDATES: ClassVar[str] = "CATEGORY_UPDATES"
    CATEGORY_FORUMS: ClassVar[str] = "CATEGORY_FORUMS"

    def to_display_dict(self) -> dict:
        result = {
            "id": self.id,
            "name": self.name,
            "type": self.label_type,
            "messageListVisibility": self.message_list_visibility,
            "labelListVisibility": self.label_list_visibility,
            "messagesTotal": self.messages_total,
            "messagesUnread": self.messages_unread,
        }
        if self.background_color:
            result["color"] = {
                "backgroundColor": self.background_color,
                "textColor": self.text_color,
            }
        return result


def get_default_labels() -> list[Label]:
    return [
        Label(id=Label.INBOX, name="INBOX", label_type="system"),
        Label(id=Label.SENT, name="SENT", label_type="system"),
        Label(id=Label.DRAFT, name="DRAFT", label_type="system"),
        Label(id=Label.TRASH, name="TRASH", label_type="system"),
        Label(id=Label.SPAM, name="SPAM", label_type="system"),
        Label(id=Label.STARRED, name="STARRED", label_type="system"),
        Label(id=Label.IMPORTANT, name="IMPORTANT", label_type="system"),
        Label(id=Label.UNREAD, name="UNREAD", label_type="system"),
    ]


class Draft(GmailRecord):

    message_id: str = Field(..., description="ID of the underlying message stored in this draft")

    def to_display_dict(self) -> dict:
        return {
            "id": self.id,
            "message": {
                "id": self.message_id,
            },
        }


class Attachment(GmailRecord):

    message_id: str = Field(..., description="ID of the message this attachment belongs to")
    filename: str = Field(..., description="Name of the attached file")
    mime_type: Optional[str] = Field(None, description="Content type of the attachment")
    size: int = Field(default=0, description="File size measured in bytes")
    data: Optional[str] = Field(None, description="Attachment content encoded as base64")

    def to_display_dict(self) -> dict:
        return {
            "attachmentId": self.id,
            "messageId": self.message_id,
            "filename": self.filename,
            "mimeType": self.mime_type,
            "size": self.size,
        }


class GmailState(BaseModel):

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    @model_validator(mode="before")
    @classmethod
    def normalize_gmail_state_fields(cls, data: dict) -> dict:
        if isinstance(data, dict):
            data = dict(data)
            if "emails" in data and "messages" not in data:
                data["messages"] = data.pop("emails")
            elif "emails" in data:
                data.pop("emails")
        return data

    messages: list[Message] = Field(default_factory=list)
    labels: list[Label] = Field(default_factory=list)
    drafts: list[Draft] = Field(default_factory=list)
    attachments: list[Attachment] = Field(default_factory=list)
    threads: list[dict] = Field(default_factory=list)

    def get_message_by_id(self, message_id: str) -> Optional[Message]:
        for message in self.messages:
            if message.id == message_id:
                return message
        return None


State = GmailState
