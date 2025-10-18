"""
Parsing services for vacancy and candidate data
"""

import re
from typing import Dict, List, Optional, Any


def normalize_language_level(level: str) -> str:
    """Normalize language level to CEFR standard"""
    level = level.lower().strip()
    
    # Map common variations to CEFR levels
    cefr_mapping = {
        "beginner": "A2",
        "elementary": "A2", 
        "intermediate": "B1",
        "upper-intermediate": "B2",
        "advanced": "C1",
        "fluent": "C1",
        "native": "C2",
        "a1": "A1",
        "a2": "A2", 
        "b1": "B1",
        "b2": "B2",
        "c1": "C1",
        "c2": "C2"
    }
    
    return cefr_mapping.get(level, "B1")  # Default to B1 if not recognized


def parse_vacancy(text: str, fields: Dict[str, Any]) -> Dict[str, Any]:
    """Parse vacancy description text and extract structured data"""
    result = {}
    
    # Extract skills from text
    skills_pattern = r"(?:skills?|technologies?|technologies?|tools?)[:\s]*(.+?)(?:\n|$)"
    skills_match = re.search(skills_pattern, text, re.IGNORECASE | re.MULTILINE)
    if skills_match:
        skills_text = skills_match.group(1)
        skills = [skill.strip().lower() for skill in re.split(r'[,;]', skills_text)]
        result["must_skills"] = skills
    
    # Extract experience requirements
    exp_pattern = r"(?:experience|exp)[:\s]*(\d+)\+?\s*(?:years?|yrs?)"
    exp_match = re.search(exp_pattern, text, re.IGNORECASE)
    if exp_match:
        result["exp_min_years"] = int(exp_match.group(1))
    
    # Extract salary range
    salary_pattern = r"(?:salary|pay)[:\s]*\$?(\d+)(?:k?)\s*[-–]\s*\$?(\d+)(?:k?)"
    salary_match = re.search(salary_pattern, text, re.IGNORECASE)
    if salary_match:
        result["salary_min"] = int(salary_match.group(1)) * 1000
        result["salary_max"] = int(salary_match.group(2)) * 1000
        result["currency"] = "USD"
    
    # Extract work format
    if re.search(r"\b(remote|work from home|wfh)\b", text, re.IGNORECASE):
        result["work_format"] = "remote"
    elif re.search(r"\b(hybrid|flexible)\b", text, re.IGNORECASE):
        result["work_format"] = "hybrid"
    elif re.search(r"\b(onsite|office|on-site)\b", text, re.IGNORECASE):
        result["work_format"] = "onsite"
    
    # Extract location
    location_pattern = r"(?:location|based in|office in)[:\s]*([A-Za-z\s,]+)"
    location_match = re.search(location_pattern, text, re.IGNORECASE)
    if location_match:
        result["location"] = location_match.group(1).strip()
    
    # Extract languages
    lang_pattern = r"(?:language|languages?)[:\s]*(.+?)(?:\n|$)"
    lang_match = re.search(lang_pattern, text, re.IGNORECASE | re.MULTILINE)
    if lang_match:
        lang_text = lang_match.group(1)
        languages = {}
        for lang_part in re.split(r'[,;]', lang_text):
            if ':' in lang_part:
                lang, level = lang_part.split(':', 1)
                languages[lang.strip().lower()] = normalize_language_level(level)
            else:
                languages[lang.strip().lower()] = "B1"  # Default level
        result["languages"] = languages
    
    # Build hard filters
    hard_filters = {}
    if result.get("exp_min_years"):
        hard_filters["min_experience"] = result["exp_min_years"]
    if result.get("work_format"):
        hard_filters["work_format"] = result["work_format"]
    if result.get("location"):
        hard_filters["location"] = result["location"]
    
    result["hard_filters"] = hard_filters
    
    return result


def parse_candidate(resume_text: str, form_fields: Dict[str, Any]) -> Dict[str, Any]:
    """Parse candidate resume text and extract structured data"""
    result = {}
    
    # Extract skills from resume
    skills_pattern = r"(?:skills?|technologies?|technologies?|tools?)[:\s]*(.+?)(?:\n|$)"
    skills_match = re.search(skills_pattern, resume_text, re.IGNORECASE | re.MULTILINE)
    if skills_match:
        skills_text = skills_match.group(1)
        skills = [skill.strip().lower() for skill in re.split(r'[,;]', skills_text)]
        result["skills"] = skills
    
    # Extract experience
    exp_pattern = r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)"
    exp_match = re.search(exp_pattern, resume_text, re.IGNORECASE)
    if exp_match:
        result["experience_years"] = int(exp_match.group(1))
    
    # Extract salary expectations
    salary_pattern = r"(?:salary|expected|desired)[:\s]*\$?(\d+)(?:k?)"
    salary_match = re.search(salary_pattern, resume_text, re.IGNORECASE)
    if salary_match:
        result["salary_desired"] = int(salary_match.group(1)) * 1000
        result["currency"] = "USD"
    
    # Extract work format preferences
    if re.search(r"\b(remote|work from home|wfh)\b", resume_text, re.IGNORECASE):
        result["work_format"] = "remote"
    elif re.search(r"\b(hybrid|flexible)\b", resume_text, re.IGNORECASE):
        result["work_format"] = "hybrid"
    elif re.search(r"\b(onsite|office|on-site)\b", resume_text, re.IGNORECASE):
        result["work_format"] = "onsite"
    
    # Extract location
    location_pattern = r"(?:location|based in|live in)[:\s]*([A-Za-z\s,]+)"
    location_match = re.search(location_pattern, resume_text, re.IGNORECASE)
    if location_match:
        result["city"] = location_match.group(1).strip()
    
    # Extract languages
    lang_pattern = r"(?:language|languages?)[:\s]*(.+?)(?:\n|$)"
    lang_match = re.search(lang_pattern, resume_text, re.IGNORECASE | re.MULTILINE)
    if lang_match:
        lang_text = lang_match.group(1)
        languages = {}
        for lang_part in re.split(r'[,;]', lang_text):
            if ':' in lang_part:
                lang, level = lang_part.split(':', 1)
                languages[lang.strip().lower()] = normalize_language_level(level)
            else:
                languages[lang.strip().lower()] = "B1"  # Default level
        result["languages"] = languages
    
    # Extract notable projects
    projects = []
    project_pattern = r"(?:project|projects?)[:\s]*(.+?)(?:\n|$)"
    project_matches = re.findall(project_pattern, resume_text, re.IGNORECASE | re.MULTILINE)
    for project in project_matches:
        projects.append({"description": project.strip()})
    if projects:
        result["notable_projects"] = projects
    
    return result
