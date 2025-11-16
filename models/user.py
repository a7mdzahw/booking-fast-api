from db import Base

from pydantic import BaseModel
from typing import TYPE_CHECKING
from enum import Enum
from sqlmodel import Field, Relationship

if TYPE_CHECKING:
    from models.reservation import Reservation


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    BLOCKED = "blocked"
    DELETED = "deleted"


class User(Base, table=True):
    __tablename__ = "users"
    id: int = Field(default=None, primary_key=True)
    clerk_id: str = Field(nullable=False)
    username: str = Field(nullable=False)
    email: str = Field(nullable=False)
    password: str | None = Field(nullable=True)
    status: UserStatus = Field(default=UserStatus.ACTIVE)
    reservations: list["Reservation"] = Relationship(back_populates="user")


class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True


class UserRegister(BaseModel):
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: str = None
