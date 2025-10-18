"""
Vacancies API endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_employer
from app.db.models import User, Vacancy
from app.schemas.vacancy import VacancyCreate, VacancyResponse
from app.services.parsing import parse_vacancy

router = APIRouter()


@router.post("/vacancies", response_model=VacancyResponse)
async def create_vacancy(
    vacancy_data: VacancyCreate,
    current_user: User = Depends(get_current_employer),
    db: Session = Depends(get_db)
) -> Any:
    """Create a new vacancy"""
    # Parse vacancy data if description text is provided
    if vacancy_data.description_text:
        parsed_data = parse_vacancy(vacancy_data.description_text, vacancy_data.dict())
        # Update vacancy_data with parsed information
        for key, value in parsed_data.items():
            if hasattr(vacancy_data, key) and value is not None:
                setattr(vacancy_data, key, value)
    
    # Create vacancy
    vacancy = Vacancy(
        employer_id=current_user.id,
        **vacancy_data.dict(exclude={"description_text"})
    )
    db.add(vacancy)
    db.commit()
    db.refresh(vacancy)
    
    return vacancy


@router.get("/vacancies/{vacancy_id}", response_model=VacancyResponse)
async def get_vacancy(
    vacancy_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get vacancy by ID"""
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vacancy not found"
        )
    return vacancy
