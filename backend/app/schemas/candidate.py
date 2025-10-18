"""
Candidate schemas
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class CandidateCreate(BaseModel):
    """Create candidate request"""
    full_name: str
    city: Optional[str] = None
    work_permit: Optional[List[str]] = None
    work_format: Optional[str] = None
    experience_years: Optional[int] = None
    education_levels: Optional[List[str]] = None
    languages: Optional[Dict[str, str]] = None
    salary_desired: Optional[int] = None
    currency: Optional[str] = None
    skills: Optional[List[str]] = None
    notable_projects: Optional[List[Dict]] = None
    resume_text: Optional[str] = None


class CandidateResponse(BaseModel):
    """Candidate response"""
    id: int
    full_name: str
    city: Optional[str]
    work_permit: Optional[List[str]]
    work_format: Optional[str]
    experience_years: Optional[int]
    education_levels: Optional[List[str]]
    languages: Optional[Dict[str, str]]
    salary_desired: Optional[int]
    currency: Optional[str]
    skills: Optional[List[str]]
    notable_projects: Optional[List[Dict]]
    created_at: str
    
    class Config:
        from_attributes = True


class CandidateListResponse(BaseModel):
    """Candidate list response"""
    candidates: List[CandidateResponse]
    total: int
    page: int
    size: int
