from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.auth.models import Role


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    role: Role
    is_active: bool
    created_at: datetime
