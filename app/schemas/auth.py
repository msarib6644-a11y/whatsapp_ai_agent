from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=150)
    business_name: str = Field(min_length=2, max_length=150)

    tenant_slug: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str

    token_type: str = "bearer"


class MessageResponse(BaseModel):
    message: str
