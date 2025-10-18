"""
Matching API endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import Candidate, Dialog, Vacancy
from app.schemas.chat import MatchStartRequest, MatchStartResponse
from app.services.gaps import find_gaps

router = APIRouter()


@router.post("/start", response_model=MatchStartResponse)
async def start_matching(
    match_data: MatchStartRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Start matching process between candidate and vacancy"""
    # Get candidate and vacancy
    candidate = db.query(Candidate).filter(Candidate.id == match_data.candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    vacancy = db.query(Vacancy).filter(Vacancy.id == match_data.vacancy_id).first()
    if not vacancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vacancy not found"
        )
    
    # Check if dialog already exists
    existing_dialog = db.query(Dialog).filter(
        Dialog.candidate_id == match_data.candidate_id,
        Dialog.vacancy_id == match_data.vacancy_id
    ).first()
    
    if existing_dialog:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dialog already exists for this candidate and vacancy"
        )
    
    # Create dialog
    dialog = Dialog(
        candidate_id=match_data.candidate_id,
        vacancy_id=match_data.vacancy_id,
        status="active"
    )
    db.add(dialog)
    db.commit()
    db.refresh(dialog)
    
    # Find gaps and get first question
    gaps_result = find_gaps(vacancy, candidate)
    
    if not gaps_result["gaps"]:
        # No gaps found, return wrapup message
        return MatchStartResponse(
            dialog_id=dialog.id,
            first_question="Thank you! We have all the information we need.",
            gap_category="wrapup",
            language="en"
        )
    
    # Get first gap question
    first_gap = gaps_result["gaps"][0]
    
    return MatchStartResponse(
        dialog_id=dialog.id,
        first_question=first_gap["question_suggestion"],
        gap_category=first_gap["category"],
        language="en"
    )
