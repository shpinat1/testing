"""
AI adapter interface with multiple implementations
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import os

from app.core.config import settings


class AIAdapter(ABC):
    """Abstract AI adapter interface"""
    
    @abstractmethod
    async def generate_questions(self, context: Dict[str, Any]) -> str:
        """Generate questions based on context"""
        pass
    
    @abstractmethod
    async def explain_reasons(self, score_payload: Dict[str, Any]) -> str:
        """Explain scoring reasons"""
        pass


class MockAIAdapter(AIAdapter):
    """Mock AI adapter for development and testing"""
    
    async def generate_questions(self, context: Dict[str, Any]) -> str:
        """Generate mock questions"""
        gap_category = context.get("gap_category", "general")
        
        questions = {
            "experience": "How many years of experience do you have in this field?",
            "skills": "What programming languages and frameworks are you most comfortable with?",
            "languages": "What languages do you speak and at what level?",
            "work_format": "What type of work arrangement do you prefer?",
            "salary": "What are your salary expectations for this role?",
            "education": "What is your educational background?",
            "general": "Is there anything specific about this role you'd like to know more about?"
        }
        
        return questions.get(gap_category, "Could you tell me more about your background?")
    
    async def explain_reasons(self, score_payload: Dict[str, Any]) -> str:
        """Generate mock explanations"""
        score = score_payload.get("score", 0)
        reasons_positive = score_payload.get("reasons_positive", [])
        reasons_negative = score_payload.get("reasons_negative", [])
        
        if score >= 80:
            return f"Excellent match! {', '.join(reasons_positive[:2])}."
        elif score >= 60:
            return f"Good match with some considerations. {', '.join(reasons_positive[:1])}."
        elif score >= 40:
            return f"Moderate match. {', '.join(reasons_negative[:1])}."
        else:
            return f"Limited match. {', '.join(reasons_negative[:2])}."


class GeminiAIAdapter(AIAdapter):
    """Google Gemini AI adapter"""
    
    def __init__(self):
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    async def generate_questions(self, context: Dict[str, Any]) -> str:
        """Generate questions using Gemini"""
        prompt = f"""
        Based on this context: {context}
        Generate a natural, conversational question to clarify the gap.
        Keep it brief and professional.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            # Fallback to mock adapter
            mock = MockAIAdapter()
            return await mock.generate_questions(context)
    
    async def explain_reasons(self, score_payload: Dict[str, Any]) -> str:
        """Explain reasons using Gemini"""
        prompt = f"""
        Explain this match score in a professional, helpful way:
        Score: {score_payload.get('score', 0)}/100
        Positive: {score_payload.get('reasons_positive', [])}
        Negative: {score_payload.get('reasons_negative', [])}
        
        Keep it concise and constructive.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            # Fallback to mock adapter
            mock = MockAIAdapter()
            return await mock.explain_reasons(score_payload)


class OpenAIAdapter(AIAdapter):
    """OpenAI GPT adapter"""
    
    def __init__(self):
        import openai
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_questions(self, context: Dict[str, Any]) -> str:
        """Generate questions using OpenAI"""
        prompt = f"""
        Based on this context: {context}
        Generate a natural, conversational question to clarify the gap.
        Keep it brief and professional.
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Fallback to mock adapter
            mock = MockAIAdapter()
            return await mock.generate_questions(context)
    
    async def explain_reasons(self, score_payload: Dict[str, Any]) -> str:
        """Explain reasons using OpenAI"""
        prompt = f"""
        Explain this match score in a professional, helpful way:
        Score: {score_payload.get('score', 0)}/100
        Positive: {score_payload.get('reasons_positive', [])}
        Negative: {score_payload.get('reasons_negative', [])}
        
        Keep it concise and constructive.
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Fallback to mock adapter
            mock = MockAIAdapter()
            return await mock.explain_reasons(score_payload)


def get_ai_adapter() -> AIAdapter:
    """Get the appropriate AI adapter based on configuration"""
    if not settings.USE_LLM:
        return MockAIAdapter()
    
    if settings.GEMINI_API_KEY:
        return GeminiAIAdapter()
    elif settings.OPENAI_API_KEY:
        return OpenAIAdapter()
    else:
        return MockAIAdapter()
