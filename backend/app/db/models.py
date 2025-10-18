"""
Database models for SmartBot MVP
"""

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, String, Text, 
    JSON, Float, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="employer")  # employer, admin
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    employer_profile = relationship("EmployerProfile", back_populates="user", uselist=False)
    vacancies = relationship("Vacancy", back_populates="employer")


class EmployerProfile(Base):
    """Employer profile information"""
    __tablename__ = "employer_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company = Column(String(255), nullable=False)
    contact_name = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="employer_profile")


class Vacancy(Base):
    """Job vacancy model"""
    __tablename__ = "vacancies"
    
    id = Column(Integer, primary_key=True, index=True)
    employer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    work_format = Column(String(50), nullable=True)  # remote, hybrid, onsite
    exp_min_years = Column(Integer, nullable=True)
    education_levels = Column(JSON, nullable=True)  # List of education levels
    languages = Column(JSON, nullable=True)  # Dict of language:level
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    currency = Column(String(10), nullable=True)
    must_skills = Column(JSON, nullable=True)  # List of required skills
    nice_skills = Column(JSON, nullable=True)  # List of preferred skills
    hard_filters = Column(JSON, nullable=True)  # Dict of hard requirements
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    employer = relationship("User", back_populates="vacancies")
    dialogs = relationship("Dialog", back_populates="vacancy")
    match_results = relationship("MatchResult", back_populates="vacancy")
    
    # Indexes
    __table_args__ = (
        Index("idx_vacancy_employer", "employer_id"),
        Index("idx_vacancy_created", "created_at"),
    )


class Candidate(Base):
    """Candidate model"""
    __tablename__ = "candidates"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    city = Column(String(255), nullable=True)
    work_permit = Column(JSON, nullable=True)  # List of countries
    work_format = Column(String(50), nullable=True)  # remote, hybrid, onsite
    experience_years = Column(Integer, nullable=True)
    education_levels = Column(JSON, nullable=True)  # List of education levels
    languages = Column(JSON, nullable=True)  # Dict of language:level
    salary_desired = Column(Integer, nullable=True)
    currency = Column(String(10), nullable=True)
    skills = Column(JSON, nullable=True)  # List of skills
    notable_projects = Column(JSON, nullable=True)  # List of projects
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    dialogs = relationship("Dialog", back_populates="candidate")
    match_results = relationship("MatchResult", back_populates="candidate")
    
    # Indexes
    __table_args__ = (
        Index("idx_candidate_created", "created_at"),
    )


class Dialog(Base):
    """Chat dialog between candidate and bot"""
    __tablename__ = "dialogs"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    vacancy_id = Column(Integer, ForeignKey("vacancies.id"), nullable=False)
    status = Column(String(20), nullable=False, default="active")  # active, closed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    candidate = relationship("Candidate", back_populates="dialogs")
    vacancy = relationship("Vacancy", back_populates="dialogs")
    messages = relationship("Message", back_populates="dialog")
    
    # Indexes
    __table_args__ = (
        Index("idx_dialog_candidate", "candidate_id"),
        Index("idx_dialog_vacancy", "vacancy_id"),
        Index("idx_dialog_status", "status"),
    )


class Message(Base):
    """Chat message in dialog"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    dialog_id = Column(Integer, ForeignKey("dialogs.id"), nullable=False)
    sender = Column(String(20), nullable=False)  # bot, candidate
    text = Column(Text, nullable=False)
    lang = Column(String(10), nullable=True)  # ru, kz, en
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    dialog = relationship("Dialog", back_populates="messages")
    
    # Indexes
    __table_args__ = (
        Index("idx_message_dialog", "dialog_id"),
        Index("idx_message_created", "created_at"),
    )


class MatchResult(Base):
    """Match scoring result between candidate and vacancy"""
    __tablename__ = "match_results"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    vacancy_id = Column(Integer, ForeignKey("vacancies.id"), nullable=False)
    score = Column(Float, nullable=False)  # 0-100
    reasons_positive = Column(JSON, nullable=True)  # List of positive reasons
    reasons_negative = Column(JSON, nullable=True)  # List of negative reasons
    hard_blocks = Column(JSON, nullable=True)  # List of hard blockers
    clarified_answers = Column(JSON, nullable=True)  # Dict of clarified answers
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    candidate = relationship("Candidate", back_populates="match_results")
    vacancy = relationship("Vacancy", back_populates="match_results")
    reason_tags = relationship("ReasonTag", back_populates="match_result")
    
    # Indexes
    __table_args__ = (
        Index("idx_match_candidate", "candidate_id"),
        Index("idx_match_vacancy", "vacancy_id"),
        Index("idx_match_score", "score"),
        UniqueConstraint("candidate_id", "vacancy_id", name="uq_match_candidate_vacancy"),
    )


class ReasonTag(Base):
    """Tags for filtering and searching match results"""
    __tablename__ = "reason_tags"
    
    id = Column(Integer, primary_key=True, index=True)
    match_result_id = Column(Integer, ForeignKey("match_results.id"), nullable=False)
    key = Column(String(100), nullable=False)  # e.g., "skill", "experience", "language"
    value = Column(String(255), nullable=False)  # e.g., "Python", "5 years", "English"
    severity = Column(String(20), nullable=False)  # positive, negative, blocker
    
    # Relationships
    match_result = relationship("MatchResult", back_populates="reason_tags")
    
    # Indexes
    __table_args__ = (
        Index("idx_reason_match", "match_result_id"),
        Index("idx_reason_key", "key"),
        Index("idx_reason_severity", "severity"),
    )
