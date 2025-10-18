"""
Chat API endpoints
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import Dialog, Message
from app.schemas.chat import DialogMessagesResponse

router = APIRouter()


@router.get("/dialogs/{dialog_id}/messages", response_model=DialogMessagesResponse)
async def get_dialog_messages(
    dialog_id: int,
    db: Session = Depends(get_db)
) -> Any:
    """Get messages for a specific dialog"""
    # Get dialog
    dialog = db.query(Dialog).filter(Dialog.id == dialog_id).first()
    if not dialog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dialog not found"
        )
    
    # Get messages
    messages = db.query(Message).filter(
        Message.dialog_id == dialog_id
    ).order_by(Message.created_at).all()
    
    return DialogMessagesResponse(
        dialog=dialog,
        messages=messages
    )
