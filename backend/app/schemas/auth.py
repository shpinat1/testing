"""
Authentication schemas
"""

from typing import Optional
from pydantic import BaseModel, EmailStr


class UserLogin(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class UserRegister(BaseModel):
    """User registration request"""
    email: EmailStr
    password: str
    role: str = "employer"


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


class UserResponse(BaseModel):
    """User response"""
    id: int
    email: str
    role: str
    created_at: str
    
    class Config:
        from_attributes = True
