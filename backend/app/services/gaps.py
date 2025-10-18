"""
Gap analysis service to identify missing information
"""

from typing import Dict, List, Any
from app.db.models import Candidate, Vacancy


def find_gaps(vacancy: Vacancy, candidate: Candidate) -> Dict[str, Any]:
    """Find gaps between candidate profile and vacancy requirements"""
    gaps = []
    strengths = []
    
    # Check experience gap
    if vacancy.exp_min_years and candidate.experience_years:
        if candidate.experience_years < vacancy.exp_min_years:
            gaps.append({
                "category": "experience",
                "description": f"Requires {vacancy.exp_min_years} years, candidate has {candidate.experience_years}",
                "severity": "high",
                "ask_if_unclear": True,
                "question_suggestion": f"How many years of experience do you have in this field? The position requires at least {vacancy.exp_min_years} years."
            })
        else:
            strengths.append(f"Meets experience requirement ({candidate.experience_years} years)")
    
    # Check skills gap
    if vacancy.must_skills and candidate.skills:
        missing_skills = []
        for required_skill in vacancy.must_skills:
            if not any(required_skill.lower() in skill.lower() for skill in candidate.skills):
                missing_skills.append(required_skill)
        
        if missing_skills:
            gaps.append({
                "category": "skills",
                "description": f"Missing required skills: {', '.join(missing_skills)}",
                "severity": "high",
                "ask_if_unclear": True,
                "question_suggestion": f"Do you have experience with {', '.join(missing_skills[:2])}? These are required for this position."
            })
        else:
            strengths.append("Has all required technical skills")
    
    # Check language gap
    if vacancy.languages and candidate.languages:
        for lang, required_level in vacancy.languages.items():
            candidate_level = candidate.languages.get(lang)
            if not candidate_level:
                gaps.append({
                    "category": "languages",
                    "description": f"Missing {lang} language requirement",
                    "severity": "medium",
                    "ask_if_unclear": True,
                    "question_suggestion": f"What is your level of {lang}? The position requires {required_level} level."
                })
            else:
                # Simple level comparison (A1 < A2 < B1 < B2 < C1 < C2)
                level_order = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}
                if level_order.get(candidate_level, 0) >= level_order.get(required_level, 0):
                    strengths.append(f"Meets {lang} language requirement")
    
    # Check work format compatibility
    if vacancy.work_format and candidate.work_format:
        if vacancy.work_format != candidate.work_format:
            if vacancy.work_format == "onsite" and candidate.work_format == "remote":
                gaps.append({
                    "category": "work_format",
                    "description": "Position is onsite but candidate prefers remote",
                    "severity": "medium",
                    "ask_if_unclear": True,
                    "question_suggestion": "This position requires working from the office. Are you comfortable with onsite work?"
                })
            elif vacancy.work_format == "remote" and candidate.work_format == "onsite":
                gaps.append({
                    "category": "work_format", 
                    "description": "Position is remote but candidate prefers onsite",
                    "severity": "low",
                    "ask_if_unclear": True,
                    "question_suggestion": "This is a remote position. Are you comfortable working remotely?"
                })
        else:
            strengths.append("Work format preferences match")
    
    # Check salary expectations
    if vacancy.salary_min and candidate.salary_desired:
        if candidate.salary_desired > vacancy.salary_max:
            gaps.append({
                "category": "salary",
                "description": f"Salary expectation ({candidate.salary_desired}) exceeds budget ({vacancy.salary_max})",
                "severity": "medium",
                "ask_if_unclear": True,
                "question_suggestion": f"What are your salary expectations? Our budget is up to {vacancy.salary_max}."
            })
        elif candidate.salary_desired < vacancy.salary_min:
            strengths.append("Salary expectations are within budget")
    
    # Check education level
    if vacancy.education_levels and candidate.education_levels:
        education_match = any(
            edu in candidate.education_levels 
            for edu in vacancy.education_levels
        )
        if not education_match:
            gaps.append({
                "category": "education",
                "description": "Education level may not meet requirements",
                "severity": "low",
                "ask_if_unclear": True,
                "question_suggestion": "What is your highest level of education? The position may require specific qualifications."
            })
        else:
            strengths.append("Education level meets requirements")
    
    # If no gaps found, add a general question
    if not gaps:
        gaps.append({
            "category": "general",
            "description": "All basic requirements seem to be met",
            "severity": "low",
            "ask_if_unclear": False,
            "question_suggestion": "Is there anything specific about this role that you'd like to know more about?"
        })
    
    return {
        "gaps": gaps[:5],  # Limit to 5 gaps
        "strengths": strengths
    }
