from datetime import datetime, timezone
from pydantic import EmailStr
from sqlmodel import SQLModel, Field, UniqueConstraint


class UserBase(SQLModel):
    email: EmailStr = Field(index=True)
    name: str
    is_active: bool = True
    is_admin: bool = False


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int

class User(UserBase, table= True):
    __table_args__ = (UniqueConstraint("email"),)

    id: int =  Field(primary_key=True)
    hashed_password: str
    is_verified: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    update_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False, 
                                sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)})

class RefreshToken(SQLModel, table= True):
    id: int = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token: str
    expires_at : datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    revoked: bool = False

