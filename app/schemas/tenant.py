from datetime import datetime
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    EmailStr,
    field_validator
)


class TenantCreateRequest(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=150
    )
    slug: str = Field(
        min_length=2,
        max_length=150,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
    )
    support_email: EmailStr | None = None
    # Remove unnecessary spaces from the name
    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value

    # Validate email length against the database column
    @field_validator("support_email")
    @classmethod
    def validate_support_email(cls, value):
        if value is not None and len(value) > 255:
            raise ValueError(
                "Support email cannot exceed 255 characters"
            )

        return value


class TenantStatusUpdate(BaseModel):

    is_active: bool


class TenantResponse(BaseModel):

    id: int

    name: str

    slug: str

    is_active: bool

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
