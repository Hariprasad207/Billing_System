from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

class CreateManagerRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=1,max_length=150)
    password: str = Field(min_length=12, max_length=256)

    @field_validator("username")
    @classmethod
    def normalized_username(cls, value: str) -> str:
        value = value.strip().lower()

        if not 3 <= len(value) <=50:
            raise ValueError("Username must contain 3 to 50 characters.")

        return value

    @field_validator("full_name")
    @classmethod
    def normalize_full_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Full name cannot be empty.")

        return value

class UpdateUserRequest(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)

    @field_validator("full_name")
    @classmethod
    def normalize_full_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Full name cannot be empty.")

        return value


class UpdateUserStatusRequest(BaseModel):
    is_active: bool


class ResetUserPasswordRequest(BaseModel):
    new_password: str = Field(min_length=12, max_length=256)


class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    is_active: bool
    roles: list[str] = Field(default_factory=list)
    created_at: datetime
    last_login_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
