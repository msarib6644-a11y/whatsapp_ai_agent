from datetime import datetime
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)


class BusinessResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    support_email: EmailStr | None
    phone: str | None
    website_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BusinessUpdateRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    support_email: EmailStr | None = None
    phone: str | None = Field(
        default=None,
        max_length=30
    )
    website_url: str | None = Field(
        default=None,
        max_length=255
    )

    # Validate business name
    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            raise ValueError(
                "Business name cannot be null"
            )

        if isinstance(value, str):
            return value.strip()
        return value
    # Validate support email length
    @field_validator("support_email")
    @classmethod
    def validate_support_email(cls, value):

        if value is not None and len(value) > 255:
            raise ValueError(
                "Support email cannot exceed 255 characters"
            )
        return value
