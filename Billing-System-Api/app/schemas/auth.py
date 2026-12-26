from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8,max_length=256)

class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=1,max_length=512)

class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=1,max_length=512)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(gt=0)
    refresh_expires_in: int = Field(gt=0)

class AuthenticatedUserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    is_active: bool
    roles: list[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

class LoginResponse(TokenResponse):
    user: AuthenticatedUserResponse

class CurrentUserResponse(AuthenticatedUserResponse):
    pass

class LogoutResponse(BaseModel):
    message: str
