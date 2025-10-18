"""
Scoring API endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import Candidate, MatchResult, Vacancy
from app.schemas.score import ScoreComputeRequest, MatchResultResponse
from app.services.scoring import compute_score

router = APIRouter()


@router.post("/compute", response_model=MatchResultResponse)
async def compute_match_score(
    score_data: ScoreComputeRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Compute match score between candidate and vacancy"""
    # Get candidate and vacancy
    candidate = db.query(Candidate).filter(Candidate.id == score_data.candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    vacancy = db.query(Vacancy).filter(Vacancy.id == score_data.vacancy_id).first()
    if not vacancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vacancy not found"
        )
    
    # Check if match result already exists
    existing_result = db.query(MatchResult).filter(
        MatchResult.candidate_id == score_data.candidate_id,
        MatchResult.vacancy_id == score_data.vacancy_id
    ).first()
    
    if existing_result:
        return existing_result
    
    # Compute score
    score_result = compute_score(candidate, vacancy)
    
    # Create match result
    match_result = MatchResult(
        candidate_id=score_data.candidate_id,
        vacancy_id=score_data.vacancy_id,
        score=score_result["score"],
        reasons_positive=score_result["reasons_positive"],
        reasons_negative=score_result["reasons_negative"],
        hard_blocks=score_result["hard_blocks"],
        clarified_answers=score_result.get("clarified_answers", {})
    )
    db.add(match_result)
    db.commit()
    db.refresh(match_result)
    
    return match_result
