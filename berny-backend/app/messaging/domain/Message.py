from datetime import datetime, timezone
from uuid import UUID

from pydantic import BaseModel, Field, computed_field, field_serializer


class Attachment(BaseModel):
    url: str
    file_type: str
    file_name: str


class Message(BaseModel):
    message_id: int
    channel_id: UUID
    sender_id: UUID
    text: str | None = Field(default=None, max_length=3000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    attachments: list[Attachment] | None = None

    @computed_field
    def time_bucket(self) -> str:
        return self.created_at.strftime("%Y-%m")

    @field_serializer("message_id")
    def serialize_message_id(self, value: int) -> str:
        return str(value)

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat().replace("+00:00", "Z")
