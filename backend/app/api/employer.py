"""
Employer API endpoints
"""

from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_employer
from app.db.models import Candidate, Dialog, MatchResult, User, Vacancy
from app.schemas.score import CandidateScoreResponse

router = APIRouter()


@router.get("/candidates", response_model=List[CandidateScoreResponse])
async def get_candidates_for_vacancy(
    vacancy_id: int = Query(..., description="Vacancy ID"),
    q: Optional[str] = Query(None, description="Search query"),
    filters: Optional[str] = Query(None, description="Filter parameters"),
    current_user: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
) -> Any:
    """Get candidates for a specific vacancy with scores"""
    # Verify vacancy belongs to current user
    vacancy = db.query(Vacancy).filter(
        Vacancy.id == vacancy_id,
        Vacancy.employer_id == current_user.id
    ).first()
    if not vacancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vacancy not found"
        )
    
    # Get match results for this vacancy
    match_results = db.query(MatchResult).filter(
        MatchResult.vacancy_id == vacancy_id
    ).order_by(MatchResult.score.desc()).all()
    
    # Build response
    candidates = []
    for result in match_results:
        candidate = db.query(Candidate).filter(Candidate.id == result.candidate_id).first()
        if not candidate:
            continue
        
        # Get dialog if exists
        dialog = db.query(Dialog).filter(
            Dialog.candidate_id == result.candidate_id,
            Dialog.vacancy_id == vacancy_id
        ).first()
        
        # Build top reasons (first 3 positive reasons)
        top_reasons = result.reasons_positive[:3] if result.reasons_positive else []
        
        # Build tags from reason tags
        tags = []
        for tag in result.reason_tags:
            tags.append(f"{tag.key}: {tag.value}")
        
        # Build show stoppers
        show_stoppers = result.hard_blocks if result.hard_blocks else []
        
        candidates.append(CandidateScoreResponse(
            candidate_id=candidate.id,
            candidate_name=candidate.full_name,
            score=result.score,
            top_reasons=top_reasons,
            tags=tags,
            show_stoppers=show_stoppers,
            dialog_id=dialog.id if dialog else None
        ))
    
    return candidates


@router.get("/dialogs/{dialog_id}/messages")
async def get_dialog_messages(
    dialog_id: int,
    current_user: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
) -> Any:
    """Get messages for a specific dialog"""
    # Get dialog and verify access
    dialog = db.query(Dialog).filter(Dialog.id == dialog_id).first()
    if not dialog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dialog not found"
        )
    
    # Verify vacancy belongs to current user
    vacancy = db.query(Vacancy).filter(
        Vacancy.id == dialog.vacancy_id,
        Vacancy.employer_id == current_user.id
    ).first()
    if not vacancy:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Get messages
    messages = db.query(dialog.messages).order_by(dialog.messages.created_at).all()
    
    return {
        "dialog": dialog,
        "messages": messages
    }
