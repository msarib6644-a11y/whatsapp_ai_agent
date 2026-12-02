from datetime import datetime
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    AnyHttpUrl
)


class FAQCreateRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=1000
    )

    answer: str = Field(
        min_length=2,
        max_length=10000
    )


class WebsiteCreateRequest(BaseModel):

    title: str = Field(
        min_length=2,
        max_length=255
    )

    url: AnyHttpUrl


class KnowledgeSourceResponse(BaseModel):

    id: int

    tenant_id: int

    created_by: int

    title: str

    source_type: str

    original_filename: str | None

    source_url: str | None

    content_text: str

    is_active: bool

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
