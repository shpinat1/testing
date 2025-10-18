"""
Candidate tests
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.db.models import Candidate

client = TestClient(app)


def test_create_candidate():
    """Test candidate creation"""
    response = client.post("/api/v1/candidates", json={
        "full_name": "John Doe",
        "city": "San Francisco",
        "work_format": "remote",
        "experience_years": 5,
        "skills": ["Python", "Django", "PostgreSQL"],
        "salary_desired": 120000,
        "currency": "USD"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "John Doe"
    assert data["city"] == "San Francisco"
    assert data["experience_years"] == 5
    assert "Python" in data["skills"]


def test_create_candidate_with_resume():
    """Test candidate creation with resume text"""
    response = client.post("/api/v1/candidates", json={
        "full_name": "Jane Smith",
        "city": "New York",
        "resume_text": """
        Senior Python Developer with 7 years experience.
        Skills: Python, Django, Flask, PostgreSQL, AWS
        Experience: Built scalable web applications
        """
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Jane Smith"
    # Parsed skills should be extracted from resume
    assert data["skills"] is not None


def test_get_candidate():
    """Test getting candidate by ID"""
    # Create candidate first
    create_response = client.post("/api/v1/candidates", json={
        "full_name": "Test Candidate",
        "city": "Test City"
    })
    candidate_id = create_response.json()["id"]
    
    # Get candidate
    response = client.get(f"/api/v1/candidates/{candidate_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Test Candidate"
    assert data["city"] == "Test City"


def test_get_nonexistent_candidate():
    """Test getting non-existent candidate"""
    response = client.get("/api/v1/candidates/99999")
    
    assert response.status_code == 404
    assert "Candidate not found" in response.json()["detail"]
