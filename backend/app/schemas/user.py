"""
Pydantic schemas for User model
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


# Shared properties
class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)


# Properties to receive on user creation
class UserCreate(UserBase):
    """User creation schema"""
    password: str = Field(..., min_length=6, max_length=100)
    role: UserRole = UserRole.USER


# Properties to receive on user update
class UserUpdate(BaseModel):
    """User update schema"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    avatar: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


# Properties to receive on password update
class PasswordUpdate(BaseModel):
    """Password update schema"""
    old_password: str
    new_password: str = Field(..., min_length=6, max_length=100)


# Properties shared by models stored in DB
class UserInDBBase(UserBase):
    """Base schema for user in database"""
    id: int
    role: UserRole
    is_active: bool
    avatar: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Additional properties to return via API
class User(UserInDBBase):
    """User response schema"""
    pass


# Additional properties stored in DB
class UserInDB(UserInDBBase):
    """User in database schema"""
    hashed_password: str


# Token schemas
class Token(BaseModel):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Token payload schema"""
    sub: Optional[int] = None
    exp: Optional[int] = None
    type: Optional[str] = None


# Login schema
class Login(BaseModel):
    """Login request schema"""
    username: str
    password: str
