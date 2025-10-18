"""
WebSocket handler for real-time chat
"""

import json
import redis
from typing import Dict, Any
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.config import settings
from app.db.models import Dialog, Message, Candidate, Vacancy
from app.services.gaps import find_gaps
from app.services.ai.adapter import get_ai_adapter

# Redis connection for session management
redis_client = redis.from_url(settings.REDIS_URL)


class ChatManager:
    """Manages chat sessions and state"""
    
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}
        self.ai_adapter = get_ai_adapter()
    
    async def connect(self, websocket: WebSocket, dialog_id: int):
        """Accept WebSocket connection"""
        await websocket.accept()
        self.active_connections[dialog_id] = websocket
    
    def disconnect(self, dialog_id: int):
        """Remove WebSocket connection"""
        if dialog_id in self.active_connections:
            del self.active_connections[dialog_id]
    
    async def send_message(self, dialog_id: int, message: Dict[str, Any]):
        """Send message to specific dialog"""
        if dialog_id in self.active_connections:
            websocket = self.active_connections[dialog_id]
            await websocket.send_text(json.dumps(message))
    
    def get_dialog_state(self, dialog_id: int) -> Dict[str, Any]:
        """Get dialog state from Redis"""
        state_key = f"dialog:{dialog_id}"
        state_data = redis_client.get(state_key)
        if state_data:
            return json.loads(state_data)
        return {"asked_so_far": [], "answers_map": {}}
    
    def save_dialog_state(self, dialog_id: int, state: Dict[str, Any]):
        """Save dialog state to Redis"""
        state_key = f"dialog:{dialog_id}"
        redis_client.setex(state_key, 3600, json.dumps(state))  # 1 hour TTL
    
    async def process_answer(self, dialog_id: int, answer_text: str, language: str = "en"):
        """Process candidate answer and generate next question"""
        db = SessionLocal()
        try:
            # Get dialog
            dialog = db.query(Dialog).filter(Dialog.id == dialog_id).first()
            if not dialog:
                await self.send_message(dialog_id, {
                    "type": "error",
                    "message": "Dialog not found"
                })
                return
            
            # Save candidate message
            candidate_message = Message(
                dialog_id=dialog_id,
                sender="candidate",
                text=answer_text,
                lang=language
            )
            db.add(candidate_message)
            db.commit()
            
            # Get dialog state
            state = self.get_dialog_state(dialog_id)
            state["answers_map"][len(state["asked_so_far"])] = answer_text
            state["asked_so_far"].append("answered")
            
            # Get candidate and vacancy
            candidate = db.query(Candidate).filter(Candidate.id == dialog.candidate_id).first()
            vacancy = db.query(Vacancy).filter(Vacancy.id == dialog.vacancy_id).first()
            
            # Find next gap
            gaps_result = find_gaps(vacancy, candidate)
            remaining_gaps = [
                gap for i, gap in enumerate(gaps_result["gaps"])
                if i >= len(state["asked_so_far"])
            ]
            
            if not remaining_gaps:
                # No more gaps, send wrapup
                await self.send_wrapup(dialog_id, db)
                return
            
            # Get next gap
            next_gap = remaining_gaps[0]
            
            # Generate question using AI adapter
            context = {
                "gap_category": next_gap["category"],
                "description": next_gap["description"],
                "severity": next_gap["severity"],
                "candidate_answers": state["answers_map"]
            }
            
            question_text = await self.ai_adapter.generate_questions(context)
            
            # Save bot message
            bot_message = Message(
                dialog_id=dialog_id,
                sender="bot",
                text=question_text,
                lang=language
            )
            db.add(bot_message)
            db.commit()
            
            # Update state
            state["asked_so_far"].append(next_gap["category"])
            self.save_dialog_state(dialog_id, state)
            
            # Send question
            await self.send_message(dialog_id, {
                "type": "question",
                "message": question_text,
                "gap_category": next_gap["category"],
                "language": language
            })
            
        except Exception as e:
            await self.send_message(dialog_id, {
                "type": "error",
                "message": f"Error processing answer: {str(e)}"
            })
        finally:
            db.close()
    
    async def send_wrapup(self, dialog_id: int, db: Session):
        """Send wrapup message and close dialog"""
        # Update dialog status
        dialog = db.query(Dialog).filter(Dialog.id == dialog_id).first()
        if dialog:
            dialog.status = "closed"
            db.commit()
        
        # Send wrapup message
        wrapup_message = Message(
            dialog_id=dialog_id,
            sender="bot",
            text="Thank you for the conversation! We have all the information we need. You can now view your match results.",
            lang="en"
        )
        db.add(wrapup_message)
        db.commit()
        
        await self.send_message(dialog_id, {
            "type": "wrapup",
            "message": "Thank you for the conversation! We have all the information we need.",
            "language": "en"
        })
        
        # Close connection
        self.disconnect(dialog_id)


# Global chat manager instance
chat_manager = ChatManager()


async def websocket_endpoint(websocket: WebSocket, dialog_id: int):
    """WebSocket endpoint for chat"""
    await chat_manager.connect(websocket, dialog_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "answer":
                answer_text = message_data.get("text", "")
                language = message_data.get("language", "en")
                await chat_manager.process_answer(dialog_id, answer_text, language)
            else:
                await chat_manager.send_message(dialog_id, {
                    "type": "error",
                    "message": "Invalid message type"
                })
                
    except WebSocketDisconnect:
        chat_manager.disconnect(dialog_id)
    except Exception as e:
        await chat_manager.send_message(dialog_id, {
            "type": "error",
            "message": f"Connection error: {str(e)}"
        })
        chat_manager.disconnect(dialog_id)
