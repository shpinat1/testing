"""
Seed script to populate database with demo data
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.db.models import User, EmployerProfile, Vacancy, Candidate, Dialog, Message, MatchResult, ReasonTag
from app.services.scoring import compute_score


def create_users(db: Session):
    """Create demo users"""
    # Create employer user
    employer_user = User(
        email="employer@demo.com",
        password_hash=get_password_hash("password123"),
        role="employer"
    )
    db.add(employer_user)
    db.flush()  # Get the ID
    
    # Create employer profile
    employer_profile = EmployerProfile(
        user_id=employer_user.id,
        company="TechCorp Inc.",
        contact_name="John Smith"
    )
    db.add(employer_profile)
    
    # Create admin user
    admin_user = User(
        email="admin@demo.com",
        password_hash=get_password_hash("password123"),
        role="admin"
    )
    db.add(admin_user)
    
    return employer_user, admin_user


def create_vacancies(db: Session, employer_user: User):
    """Create demo vacancies"""
    # Java Backend Developer vacancy
    java_vacancy = Vacancy(
        employer_id=employer_user.id,
        title="Senior Java Backend Developer",
        location="New York, NY",
        work_format="hybrid",
        exp_min_years=5,
        education_levels=["Bachelor", "Master"],
        languages={"english": "C1", "spanish": "B2"},
        salary_min=120000,
        salary_max=180000,
        currency="USD",
        must_skills=["Java", "Spring Boot", "PostgreSQL", "Docker", "AWS"],
        nice_skills=["Kubernetes", "Redis", "Elasticsearch", "Microservices"],
        hard_filters={
            "min_experience": 5,
            "work_format": "hybrid",
            "location": "New York, NY"
        }
    )
    db.add(java_vacancy)
    
    # Frontend React Developer vacancy
    react_vacancy = Vacancy(
        employer_id=employer_user.id,
        title="Frontend React Developer",
        location="San Francisco, CA",
        work_format="remote",
        exp_min_years=3,
        education_levels=["Bachelor"],
        languages={"english": "B2"},
        salary_min=90000,
        salary_max=140000,
        currency="USD",
        must_skills=["React", "TypeScript", "JavaScript", "HTML", "CSS"],
        nice_skills=["Next.js", "Redux", "Jest", "Storybook", "Figma"],
        hard_filters={
            "min_experience": 3,
            "work_format": "remote"
        }
    )
    db.add(react_vacancy)
    
    return java_vacancy, react_vacancy


def create_candidates(db: Session):
    """Create demo candidates"""
    # Experienced Java developer
    java_candidate = Candidate(
        full_name="Alice Johnson",
        city="New York, NY",
        work_permit=["USA"],
        work_format="hybrid",
        experience_years=7,
        education_levels=["Master"],
        languages={"english": "C2", "spanish": "B1"},
        salary_desired=150000,
        currency="USD",
        skills=["Java", "Spring Boot", "PostgreSQL", "Docker", "AWS", "Kubernetes", "Microservices"],
        notable_projects=[
            {"name": "E-commerce Platform", "description": "Built scalable microservices architecture"},
            {"name": "Payment Gateway", "description": "Implemented secure payment processing system"}
        ]
    )
    db.add(java_candidate)
    
    # Junior React developer
    react_candidate = Candidate(
        full_name="Bob Smith",
        city="San Francisco, CA",
        work_permit=["USA"],
        work_format="remote",
        experience_years=2,
        education_levels=["Bachelor"],
        languages={"english": "B2"},
        salary_desired=95000,
        currency="USD",
        skills=["React", "TypeScript", "JavaScript", "HTML", "CSS", "Next.js", "Redux"],
        notable_projects=[
            {"name": "Portfolio Website", "description": "Built responsive portfolio with React and TypeScript"},
            {"name": "Task Management App", "description": "Created full-stack task management application"}
        ]
    )
    db.add(react_candidate)
    
    # Mismatched candidate
    mismatch_candidate = Candidate(
        full_name="Charlie Brown",
        city="Chicago, IL",
        work_permit=["USA"],
        work_format="onsite",
        experience_years=1,
        education_levels=["Associate"],
        languages={"english": "B1"},
        salary_desired=200000,
        currency="USD",
        skills=["PHP", "WordPress", "MySQL"],
        notable_projects=[
            {"name": "WordPress Blog", "description": "Created custom WordPress theme"}
        ]
    )
    db.add(mismatch_candidate)
    
    return java_candidate, react_candidate, mismatch_candidate


def create_dialogs_and_messages(db: Session, candidates, vacancies):
    """Create demo dialogs and messages"""
    # Dialog 1: Alice (Java candidate) with Java vacancy
    dialog1 = Dialog(
        candidate_id=candidates[0].id,
        vacancy_id=vacancies[0].id,
        status="closed"
    )
    db.add(dialog1)
    db.flush()
    
    # Messages for dialog 1
    messages1 = [
        Message(dialog_id=dialog1.id, sender="bot", text="Hello Alice! I see you're interested in our Senior Java Backend Developer position. Can you tell me about your experience with microservices architecture?", lang="en"),
        Message(dialog_id=dialog1.id, sender="candidate", text="I have 3 years of experience building microservices with Spring Boot. I've worked on projects involving service discovery, API gateways, and distributed systems.", lang="en"),
        Message(dialog_id=dialog1.id, sender="bot", text="Excellent! What about your experience with cloud platforms like AWS?", lang="en"),
        Message(dialog_id=dialog1.id, sender="candidate", text="I'm AWS certified and have deployed applications using EC2, RDS, S3, and Lambda. I also have experience with containerization using Docker.", lang="en"),
        Message(dialog_id=dialog1.id, sender="bot", text="Perfect! Thank you for the information. We have everything we need to evaluate your application.", lang="en")
    ]
    for msg in messages1:
        db.add(msg)
    
    # Dialog 2: Bob (React candidate) with React vacancy
    dialog2 = Dialog(
        candidate_id=candidates[1].id,
        vacancy_id=vacancies[1].id,
        status="closed"
    )
    db.add(dialog2)
    db.flush()
    
    # Messages for dialog 2
    messages2 = [
        Message(dialog_id=dialog2.id, sender="bot", text="Hi Bob! I see you're interested in our Frontend React Developer position. Can you tell me about your experience with TypeScript?", lang="en"),
        Message(dialog_id=dialog2.id, sender="candidate", text="I've been using TypeScript for about 2 years. I love the type safety it provides and have worked on several projects with complex type definitions.", lang="en"),
        Message(dialog_id=dialog2.id, sender="bot", text="Great! What about your experience with state management libraries like Redux?", lang="en"),
        Message(dialog_id=dialog2.id, sender="candidate", text="I have experience with Redux Toolkit and have built applications with complex state management. I also know Zustand for simpler state needs.", lang="en"),
        Message(dialog_id=dialog2.id, sender="bot", text="Excellent! Thank you for sharing your experience. We have all the information we need.", lang="en")
    ]
    for msg in messages2:
        db.add(msg)
    
    return [dialog1, dialog2]


def create_match_results(db: Session, candidates, vacancies, dialogs):
    """Create demo match results"""
    # Match Alice with Java vacancy
    alice_java_score = compute_score(candidates[0], vacancies[0])
    match1 = MatchResult(
        candidate_id=candidates[0].id,
        vacancy_id=vacancies[0].id,
        score=alice_java_score["score"],
        reasons_positive=alice_java_score["reasons_positive"],
        reasons_negative=alice_java_score["reasons_negative"],
        hard_blocks=alice_java_score["hard_blocks"],
        clarified_answers={"microservices": "3 years experience", "aws": "AWS certified"}
    )
    db.add(match1)
    db.flush()
    
    # Add reason tags for match1
    tags1 = [
        ReasonTag(match_result_id=match1.id, key="experience", value="7 years", severity="positive"),
        ReasonTag(match_result_id=match1.id, key="skills", value="Java, Spring Boot", severity="positive"),
        ReasonTag(match_result_id=match1.id, key="cloud", value="AWS certified", severity="positive"),
        ReasonTag(match_result_id=match1.id, key="location", value="New York, NY", severity="positive")
    ]
    for tag in tags1:
        db.add(tag)
    
    # Match Bob with React vacancy
    bob_react_score = compute_score(candidates[1], vacancies[1])
    match2 = MatchResult(
        candidate_id=candidates[1].id,
        vacancy_id=vacancies[1].id,
        score=bob_react_score["score"],
        reasons_positive=bob_react_score["reasons_positive"],
        reasons_negative=bob_react_score["reasons_negative"],
        hard_blocks=bob_react_score["hard_blocks"],
        clarified_answers={"typescript": "2 years experience", "redux": "Redux Toolkit experience"}
    )
    db.add(match2)
    db.flush()
    
    # Add reason tags for match2
    tags2 = [
        ReasonTag(match_result_id=match2.id, key="skills", value="React, TypeScript", severity="positive"),
        ReasonTag(match_result_id=match2.id, key="state_management", value="Redux, Zustand", severity="positive"),
        ReasonTag(match_result_id=match2.id, key="experience", value="2 years", severity="negative"),
        ReasonTag(match_result_id=match2.id, key="work_format", value="Remote", severity="positive")
    ]
    for tag in tags2:
        db.add(tag)
    
    # Match Charlie with Java vacancy (poor match)
    charlie_java_score = compute_score(candidates[2], vacancies[0])
    match3 = MatchResult(
        candidate_id=candidates[2].id,
        vacancy_id=vacancies[0].id,
        score=charlie_java_score["score"],
        reasons_positive=charlie_java_score["reasons_positive"],
        reasons_negative=charlie_java_score["reasons_negative"],
        hard_blocks=charlie_java_score["hard_blocks"]
    )
    db.add(match3)
    db.flush()
    
    # Add reason tags for match3
    tags3 = [
        ReasonTag(match_result_id=match3.id, key="skills", value="PHP, WordPress", severity="negative"),
        ReasonTag(match_result_id=match3.id, key="experience", value="1 year", severity="negative"),
        ReasonTag(match_result_id=match3.id, key="salary", value="$200k expectation", severity="negative"),
        ReasonTag(match_result_id=match3.id, key="work_format", value="Onsite vs Hybrid", severity="negative")
    ]
    for tag in tags3:
        db.add(tag)


def main():
    """Main seed function"""
    print("🌱 Seeding database with demo data...")
    
    # Create database tables
    from app.core.database import Base
    Base.metadata.create_all(bind=engine)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Create users
        print("👥 Creating users...")
        employer_user, admin_user = create_users(db)
        
        # Create vacancies
        print("💼 Creating vacancies...")
        java_vacancy, react_vacancy = create_vacancies(db, employer_user)
        vacancies = [java_vacancy, react_vacancy]
        db.flush()  # Flush to get IDs
        
        # Create candidates
        print("👤 Creating candidates...")
        java_candidate, react_candidate, mismatch_candidate = create_candidates(db)
        candidates = [java_candidate, react_candidate, mismatch_candidate]
        db.flush()  # Flush to get IDs
        
        # Create dialogs and messages
        print("💬 Creating dialogs and messages...")
        dialogs = create_dialogs_and_messages(db, candidates, vacancies)
        
        # Create match results
        print("📊 Creating match results...")
        create_match_results(db, candidates, vacancies, dialogs)
        
        # Commit all changes
        db.commit()
        
        print("✅ Database seeded successfully!")
        print("\n📋 Demo Accounts:")
        print("  Employer: employer@demo.com / password123")
        print("  Admin: admin@demo.com / password123")
        print("\n🎯 Demo Data Created:")
        print(f"  - 2 Users (1 employer, 1 admin)")
        print(f"  - 2 Vacancies (Java Backend, React Frontend)")
        print(f"  - 3 Candidates (Alice, Bob, Charlie)")
        print(f"  - 2 Dialog conversations")
        print(f"  - 3 Match results with scores")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
