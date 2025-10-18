"""
Scoring schemas
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class ScoreComputeRequest(BaseModel):
    """Compute score request"""
    candidate_id: int
    vacancy_id: int


class ReasonTagResponse(BaseModel):
    """Reason tag response"""
    id: int
    key: str
    value: str
    severity: str
    
    class Config:
        from_attributes = True


class MatchResultResponse(BaseModel):
    """Match result response"""
    id: int
    candidate_id: int
    vacancy_id: int
    score: float
    reasons_positive: Optional[List[str]]
    reasons_negative: Optional[List[str]]
    hard_blocks: Optional[List[str]]
    clarified_answers: Optional[Dict]
    created_at: str
    reason_tags: Optional[List[ReasonTagResponse]] = []
    
    class Config:
        from_attributes = True


class CandidateScoreResponse(BaseModel):
    """Candidate with score for employer view"""
    candidate_id: int
    candidate_name: str
    score: float
    top_reasons: List[str]
    tags: List[str]
    show_stoppers: List[str]
    dialog_id: Optional[int] = None
