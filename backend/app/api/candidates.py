"""
Candidates API endpoints
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import Candidate
from app.schemas.candidate import CandidateCreate, CandidateResponse
from app.services.parsing import parse_candidate

router = APIRouter()


@router.post("/candidates", response_model=CandidateResponse)
async def create_candidate(
    candidate_data: CandidateCreate,
    db: Session = Depends(get_db)
) -> Any:
    """Create a new candidate"""
    # Parse candidate data if resume text is provided
    if candidate_data.resume_text:
        parsed_data = parse_candidate(candidate_data.resume_text, candidate_data.dict())
        # Update candidate_data with parsed information
        for key, value in parsed_data.items():
            if hasattr(candidate_data, key) and value is not None:
                setattr(candidate_data, key, value)
    
    # Create candidate
    candidate = Candidate(**candidate_data.dict(exclude={"resume_text"}))
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    
    return candidate


@router.get("/candidates/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get candidate by ID"""
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    return candidate
