"""
Scoring service to calculate match scores between candidates and vacancies
"""

from typing import Dict, List, Any
from app.db.models import Candidate, Vacancy


def compute_score(candidate: Candidate, vacancy: Vacancy) -> Dict[str, Any]:
    """Compute match score between candidate and vacancy"""
    score = 0
    max_score = 100
    reasons_positive = []
    reasons_negative = []
    hard_blocks = []
    
    # Experience scoring (30 points max)
    exp_score = 0
    if vacancy.exp_min_years and candidate.experience_years:
        if candidate.experience_years >= vacancy.exp_min_years:
            exp_score = 30
            reasons_positive.append(f"Meets experience requirement ({candidate.experience_years} years)")
        else:
            exp_score = max(0, (candidate.experience_years / vacancy.exp_min_years) * 30)
            reasons_negative.append(f"Below experience requirement ({candidate.experience_years}/{vacancy.exp_min_years} years)")
    elif candidate.experience_years:
        exp_score = min(30, candidate.experience_years * 5)  # 5 points per year
        reasons_positive.append(f"Has {candidate.experience_years} years of experience")
    
    score += exp_score
    
    # Skills scoring (30 points max)
    skills_score = 0
    if vacancy.must_skills and candidate.skills:
        matched_skills = 0
        for required_skill in vacancy.must_skills:
            if any(required_skill.lower() in skill.lower() for skill in candidate.skills):
                matched_skills += 1
            else:
                hard_blocks.append(f"Missing required skill: {required_skill}")
        
        skills_score = (matched_skills / len(vacancy.must_skills)) * 30
        if matched_skills == len(vacancy.must_skills):
            reasons_positive.append("Has all required technical skills")
        else:
            reasons_negative.append(f"Missing {len(vacancy.must_skills) - matched_skills} required skills")
    elif candidate.skills:
        skills_score = min(30, len(candidate.skills) * 2)  # 2 points per skill
        reasons_positive.append(f"Has {len(candidate.skills)} technical skills")
    
    score += skills_score
    
    # Language scoring (10 points max)
    lang_score = 0
    if vacancy.languages and candidate.languages:
        lang_matches = 0
        for lang, required_level in vacancy.languages.items():
            candidate_level = candidate.languages.get(lang)
            if candidate_level:
                # Simple level comparison
                level_order = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}
                if level_order.get(candidate_level, 0) >= level_order.get(required_level, 0):
                    lang_matches += 1
                else:
                    reasons_negative.append(f"{lang} level below requirement ({candidate_level}/{required_level})")
            else:
                reasons_negative.append(f"Missing {lang} language requirement")
        
        lang_score = (lang_matches / len(vacancy.languages)) * 10
        if lang_matches == len(vacancy.languages):
            reasons_positive.append("Meets all language requirements")
    elif candidate.languages:
        lang_score = min(10, len(candidate.languages) * 2)  # 2 points per language
        reasons_positive.append(f"Speaks {len(candidate.languages)} languages")
    
    score += lang_score
    
    # Education scoring (10 points max)
    edu_score = 0
    if vacancy.education_levels and candidate.education_levels:
        education_match = any(
            edu in candidate.education_levels 
            for edu in vacancy.education_levels
        )
        if education_match:
            edu_score = 10
            reasons_positive.append("Education level meets requirements")
        else:
            edu_score = 5  # Partial credit
            reasons_negative.append("Education level may not meet requirements")
    elif candidate.education_levels:
        edu_score = 5  # Partial credit for having education
        reasons_positive.append("Has relevant education")
    
    score += edu_score
    
    # Work format scoring (10 points max)
    format_score = 0
    if vacancy.work_format and candidate.work_format:
        if vacancy.work_format == candidate.work_format:
            format_score = 10
            reasons_positive.append("Work format preferences match")
        else:
            format_score = 5  # Partial credit
            reasons_negative.append(f"Work format mismatch ({candidate.work_format} vs {vacancy.work_format})")
    elif candidate.work_format:
        format_score = 5  # Partial credit
        reasons_positive.append("Has work format preference")
    
    score += format_score
    
    # Salary scoring (5 points max)
    salary_score = 0
    if vacancy.salary_min and vacancy.salary_max and candidate.salary_desired:
        if vacancy.salary_min <= candidate.salary_desired <= vacancy.salary_max:
            salary_score = 5
            reasons_positive.append("Salary expectations within budget")
        elif candidate.salary_desired < vacancy.salary_min:
            salary_score = 3  # Partial credit
            reasons_positive.append("Salary expectations below budget")
        else:
            salary_score = 0
            reasons_negative.append("Salary expectations exceed budget")
    elif candidate.salary_desired:
        salary_score = 2  # Partial credit
        reasons_positive.append("Has salary expectations")
    
    score += salary_score
    
    # Domain/industry scoring (5 points max)
    domain_score = 5  # Default credit for having a profile
    if candidate.notable_projects:
        domain_score = 5
        reasons_positive.append("Has notable projects")
    elif candidate.skills:
        domain_score = 3  # Partial credit
        reasons_positive.append("Has technical background")
    
    score += domain_score
    
    # Apply hard blockers (cap at 49 if any hard blocks)
    if hard_blocks:
        score = min(score, 49)
    
    # Ensure score is between 0 and 100
    score = max(0, min(100, score))
    
    return {
        "score": round(score, 1),
        "reasons_positive": reasons_positive,
        "reasons_negative": reasons_negative,
        "hard_blocks": hard_blocks,
        "clarified_answers": {}  # Will be populated during chat
    }
