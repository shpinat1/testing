"""
Vacancy schemas
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class VacancyCreate(BaseModel):
    """Create vacancy request"""
    title: str
    location: Optional[str] = None
    work_format: Optional[str] = None
    exp_min_years: Optional[int] = None
    education_levels: Optional[List[str]] = None
    languages: Optional[Dict[str, str]] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    currency: Optional[str] = None
    must_skills: Optional[List[str]] = None
    nice_skills: Optional[List[str]] = None
    hard_filters: Optional[Dict] = None
    description_text: Optional[str] = None


class VacancyResponse(BaseModel):
    """Vacancy response"""
    id: int
    employer_id: int
    title: str
    location: Optional[str]
    work_format: Optional[str]
    exp_min_years: Optional[int]
    education_levels: Optional[List[str]]
    languages: Optional[Dict[str, str]]
    salary_min: Optional[int]
    salary_max: Optional[int]
    currency: Optional[str]
    must_skills: Optional[List[str]]
    nice_skills: Optional[List[str]]
    hard_filters: Optional[Dict]
    created_at: str
    
    class Config:
        from_attributes = True


class VacancyListResponse(BaseModel):
    """Vacancy list response"""
    vacancies: List[VacancyResponse]
    total: int
    page: int
    size: int
