"""
Chat and matching schemas
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class MatchStartRequest(BaseModel):
    """Start matching process request"""
    candidate_id: int
    vacancy_id: int


class MatchStartResponse(BaseModel):
    """Start matching process response"""
    dialog_id: int
    first_question: str
    gap_category: str
    language: str = "en"


class ChatMessage(BaseModel):
    """Chat message"""
    type: str  # "question", "answer", "wrapup"
    text: str
    language: Optional[str] = None
    gap_category: Optional[str] = None


class ChatAnswer(BaseModel):
    """Chat answer from client"""
    text: str
    language: Optional[str] = "en"


class DialogResponse(BaseModel):
    """Dialog response"""
    id: int
    candidate_id: int
    vacancy_id: int
    status: str
    created_at: str
    
    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """Message response"""
    id: int
    dialog_id: int
    sender: str
    text: str
    language: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True


class DialogMessagesResponse(BaseModel):
    """Dialog messages response"""
    dialog: DialogResponse
    messages: List[MessageResponse]
