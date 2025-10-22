"""
Pre-compute and cache data for demo personas.

Warms Redis caches with:
- CRS scores and breakdowns
- Career recommendations
- Job matches
- Salary predictions
- Placement probabilities
- University analytics
"""

import asyncio
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin
from models.job import Job
from models.career_path import CareerPath
from config import settings

# Import services
try:
    from services.crs_calculator import CRSCalculator
    from services.redis_client import RedisClient
    from services.recommendation_service import RecommendationService
    from services.matching_service import MatchingService
    from services.prediction_service import PredictionService
    from services.university_analytics_service import UniversityAnalyticsService
    SERVICES_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Warning: Could not import services: {e}")
    print("Cache warming will be skipped. Services may not be initialized yet.")
    SERVICES_AVAILABLE = False


async def precompute_demo_caches() -> bool:
    """Pre-compute and cache data for demo personas with all services."""
    
    print(f"\n{'='*60}")
    print(f"Pre-computing Demo Caches")
    print(f"{'='*60}\n")
    print("This will warm Redis caches for instant demo performance.\n")
    
    if not SERVICES_AVAILABLE:
        print("⚠️  Services not available. Skipping cache warming.")
        print("Caches will be populated on first access.\n")
        return False
    
    # Initialize services
    try:
        redis_client = RedisClient()
        crs_calculator = CRSCalculator()
        recommendation_service = RecommendationService()
        matching_service = MatchingService()
        prediction_service = PredictionService()
        analytics_service = UniversityAnalyticsService()
    except Exception as e:
        print(f"⚠️  Failed to initialize services: {e}")
        print("Skipping cache warming.\n")
        return False
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    cached_items = 0
    errors = 0
    
    async with async_session() as session:
        # Load demo personas
        print("Loading demo personas...")
        
        # Student personas with relationships
        result = await session.execute(
            select(Student)
            .where(
                Student.email.in_([
                    'priya.star@demo.odisha.edu',
                    'raj.average@demo.odisha.edu',
                    'anita.struggling@demo.odisha.edu'
                ])
            )
            .options(
                selectinload(Student.skills),
                selectinload(Student.certifications),
                selectinload(Student.projects)
            )
        )
        students = result.scalars().all()
        
        # Placement officer
        result = await session.execute(
            select(UniversityAdmin).where(
                UniversityAdmin.email == 'dr.mishra@demo.college.edu'
            )
        )
        placement_officer = result.scalar_one_or_none()
        
        # Recruiter
        result = await session.execute(
            select(Employer).where(
                Employer.email == 'rahul.recruiter@tcs.com'
            )
        )
        recruiter = result.scalar_one_or_none()
        
        # Recruiter's jobs
        recruiter_jobs = []
        if recruiter:
            result = await session.execute(
                select(Job).where(Job.employer_id == recruiter.id)
            )
            recruiter_jobs = result.scalars().all()
        
        if not students:
            print("⚠️  No student personas found. Please run create_demo_personas.py first.")
            return False
        
        print(f"✓ Loaded {len(students)} student personas\n")
        
        # ==== SECTION 1: STUDENT PERSONAS - CRS, RECOMMENDATIONS, MATCHES, PREDICTIONS ====
        print("="*60)
        print("SECTION 1: Student Persona Caches")
        print("="*60 + "\n")
        
        # Load active jobs for matching
        jobs_result = await session.execute(
            select(Job)
            .where(Job.status == 'active')
            .options(selectinload(Job.skills))
        )
        active_jobs = jobs_result.scalars().all()
        print(f"✓ Loaded {len(active_jobs)} active jobs for matching\n")
        
        # Load career paths for recommendations
        career_paths_result = await session.execute(
            select(CareerPath).where(CareerPath.is_active == True)
        )
        career_paths = career_paths_result.scalars().all()
        print(f"✓ Loaded {len(career_paths)} career paths for recommendations\n")
        
        for student in students:
            print(f"\nCaching data for {student.first_name} {student.last_name}...")
            persona_errors = 0
            persona_cached = 0
            
            try:
                # 1. Calculate and cache CRS with breakdown
                crs_data = crs_calculator.calculate_crs(student)
                
                await redis_client.set(
                    f"crs:{student.id}",
                    crs_data,
                    ttl=3600  # 1 hour
                )
                
                await redis_client.set(
                    f"crs:score:{student.id}",
                    crs_data['overall_score'],
                    ttl=3600
                )
                
                persona_cached += 2
                print(f"  ✓ CRS: {crs_data['overall_score']}")
                
            except Exception as e:
                print(f"  ✗ CRS calculation failed: {e}")
                persona_errors += 1
            
            try:
                # 2. Generate and cache career recommendations (top 3)
                if career_paths:
                    recommendations = await recommendation_service.get_recommendations(
                        student=student,
                        career_paths=career_paths,
                        top_k=3
                    )
                    
                    await redis_client.set(
                        f"recommendations:{student.id}:3",
                        recommendations,
                        ttl=86400  # 24 hours (stable data)
                    )
                    
                    persona_cached += 1
                    print(f"  ✓ Recommendations: {len(recommendations)} cached")
                
            except Exception as e:
                print(f"  ✗ Recommendations failed: {e}")
                persona_errors += 1
            
            try:
                # 3. Calculate and cache job matches (top 20)
                if active_jobs:
                    job_matches = []
                    for job in active_jobs[:50]:  # Limit to first 50 jobs for demo
                        try:
                            match_score, explanation = matching_service.calculate_match_score(student, job)
                            job_matches.append({
                                "job_id": str(job.id),
                                "match_score": match_score,
                                "explanation": explanation
                            })
                        except:
                            continue
                    
                    # Sort by score and take top 20
                    job_matches.sort(key=lambda x: x['match_score'], reverse=True)
                    top_matches = job_matches[:20]
                    
                    await redis_client.set(
                        f"matches:student:{student.id}:jobs:20",
                        top_matches,
                        ttl=3600  # 1 hour (dynamic data)
                    )
                    
                    persona_cached += 1
                    avg_score = sum(m['match_score'] for m in top_matches[:5]) / min(len(top_matches), 5) if top_matches else 0
                    print(f"  ✓ Job Matches: {len(top_matches)} cached (avg top-5 score: {avg_score:.1f})")
                
            except Exception as e:
                print(f"  ✗ Job matching failed: {e}")
                persona_errors += 1
            
            try:
                # 4. Predict and cache salary
                salary_prediction = await prediction_service.predict_salary(student, include_confidence=True)
                
                await redis_client.set(
                    f"prediction:salary:{student.id}",
                    salary_prediction,
                    ttl=3600  # 1 hour
                )
                
                persona_cached += 1
                print(f"  ✓ Salary Prediction: ₹{salary_prediction['predicted_salary']:.1f} LPA")
                
            except Exception as e:
                print(f"  ✗ Salary prediction failed: {e}")
                persona_errors += 1
            
            try:
                # 5. Predict and cache placement probability
                placement_prediction = await prediction_service.predict_placement_probability(student)
                
                await redis_client.set(
                    f"prediction:placement:{student.id}",
                    placement_prediction,
                    ttl=3600  # 1 hour
                )
                
                persona_cached += 1
                print(f"  ✓ Placement Probability: {placement_prediction['placement_percentage']}%")
                
            except Exception as e:
                print(f"  ✗ Placement prediction failed: {e}")
                persona_errors += 1
            
            cached_items += persona_cached
            errors += persona_errors
            print(f"  → {student.first_name}: {persona_cached} items cached, {persona_errors} errors")
        
        # ==== SECTION 2: PLACEMENT OFFICER - UNIVERSITY ANALYTICS ====
        if placement_officer:
            print("\n" + "="*60)
            print("SECTION 2: Placement Officer Analytics")
            print("="*60 + "\n")
            print(f"Caching analytics for {placement_officer.first_name} {placement_officer.last_name}...")
            
            try:
                # Calculate and cache overview metrics
                overview_metrics = await analytics_service.calculate_overview_metrics(
                    college_id=str(placement_officer.college_id),
                    db=session
                )
                
                await redis_client.set(
                    f"university:analytics:overview:{placement_officer.college_id}",
                    overview_metrics,
                    ttl=86400  # 24 hours (stable data)
                )
                
                cached_items += 1
                print(f"  ✓ Overview Analytics: {overview_metrics['total_students']} students, {overview_metrics['placement_rate']}% placement rate")
                
            except Exception as e:
                print(f"  ✗ Overview analytics failed: {e}")
                errors += 1
            
            # Cache department-wise analytics
            try:
                # Get unique departments for this college
                dept_result = await session.execute(
                    select(Student.branch)
                    .where(Student.college_id == placement_officer.college_id)
                    .distinct()
                )
                departments = [row[0] for row in dept_result.fetchall() if row[0]]
                
                for dept in departments:
                    try:
                        dept_metrics = await analytics_service.calculate_department_metrics(
                            college_id=str(placement_officer.college_id),
                            department=dept,
                            db=session
                        )
                        
                        await redis_client.set(
                            f"university:analytics:dept:{placement_officer.college_id}:{dept}",
                            dept_metrics,
                            ttl=86400  # 24 hours
                        )
                        
                        cached_items += 1
                        
                    except Exception as e:
                        print(f"  ✗ Department analytics failed for {dept}: {e}")
                        errors += 1
                
                print(f"  ✓ Department Analytics: {len(departments)} departments cached")
                
            except Exception as e:
                print(f"  ✗ Department analytics failed: {e}")
                errors += 1
        
        # ==== SECTION 3: RECRUITER - CANDIDATE MATCHES ====
        if recruiter and recruiter_jobs:
            print("\n" + "="*60)
            print("SECTION 3: Recruiter Candidate Matches")
            print("="*60 + "\n")
            print(f"Caching candidate matches for {recruiter.company_name}...")
            
            # Get all eligible students for matching
            eligible_students_result = await session.execute(
                select(Student)
                .where(Student.year.in_([3, 4]))
                .options(
                    selectinload(Student.skills),
                    selectinload(Student.certifications),
                    selectinload(Student.projects),
                    selectinload(Student.college)
                )
                .limit(100)  # Limit for demo performance
            )
            eligible_students = eligible_students_result.scalars().all()
            
            print(f"  Loaded {len(eligible_students)} eligible students")
            
            for job in recruiter_jobs:
                try:
                    # Calculate matches for all eligible students
                    candidate_matches = []
                    for student in eligible_students:
                        try:
                            match_score, explanation = matching_service.calculate_match_score(student, job)
                            candidate_matches.append({
                                "student_id": str(student.id),
                                "name": f"{student.first_name} {student.last_name}",
                                "match_score": match_score,
                                "explanation": explanation
                            })
                        except:
                            continue
                    
                    # Sort by score and take top 20
                    candidate_matches.sort(key=lambda x: x['match_score'], reverse=True)
                    top_candidates = candidate_matches[:20]
                    
                    await redis_client.set(
                        f"matches:job:{job.id}:candidates:20",
                        top_candidates,
                        ttl=3600  # 1 hour (dynamic data)
                    )
                    
                    cached_items += 1
                    avg_score = sum(c['match_score'] for c in top_candidates[:5]) / min(len(top_candidates), 5) if top_candidates else 0
                    print(f"  ✓ {job.title}: {len(top_candidates)} candidates (avg top-5 score: {avg_score:.1f})")
                    
                except Exception as e:
                    print(f"  ✗ Candidate matching failed for {job.title}: {e}")
                    errors += 1
        
        # ==== SECTION 4: VERIFICATION - READ BACK SAMPLE KEYS ====
        print("\n" + "="*60)
        print("SECTION 4: Cache Verification")
        print("="*60 + "\n")
        print("Verifying sample cache keys...")
        
        verification_success = True
        sample_checks = 0
        
        # Verify student caches
        for student in students[:1]:  # Check first student
            keys_to_check = [
                f"crs:{student.id}",
                f"crs:score:{student.id}",
                f"recommendations:{student.id}:3",
                f"matches:student:{student.id}:jobs:20",
                f"prediction:salary:{student.id}",
                f"prediction:placement:{student.id}"
            ]
            
            for key in keys_to_check:
                if await redis_client.exists(key):
                    sample_checks += 1
                else:
                    print(f"  ✗ Missing key: {key}")
                    verification_success = False
        
        # Verify placement officer caches
        if placement_officer:
            key = f"university:analytics:overview:{placement_officer.college_id}"
            if await redis_client.exists(key):
                sample_checks += 1
            else:
                print(f"  ✗ Missing key: {key}")
                verification_success = False
        
        # Verify recruiter caches
        if recruiter_jobs:
            key = f"matches:job:{recruiter_jobs[0].id}:candidates:20"
            if await redis_client.exists(key):
                sample_checks += 1
            else:
                print(f"  ✗ Missing key: {key}")
                verification_success = False
        
        if verification_success:
            print(f"  ✓ All {sample_checks} sample keys verified successfully!")
        
        print(f"\n{'='*60}")
        print(f"Cache Warming Complete!")
        print(f"{'='*60}\n")
        print(f"Summary:")
        print(f"  ✓ Items cached: {cached_items}")
        print(f"  ✗ Errors: {errors}")
        print(f"  ✓ Verification: {'PASSED' if verification_success else 'FAILED'}")
        print(f"\nRedis cache is warmed with:")
        print(f"  • CRS scores and breakdowns")
        print(f"  • Career recommendations (top 3)")
        print(f"  • Job matches (top 20 per student)")
        print(f"  • Salary and placement predictions")
        print(f"  • University analytics (overview + departments)")
        print(f"  • Recruiter candidate matches (top 20 per job)")
        print(f"\nCaches ready for instant demo performance!\n")
        
        # Return True only if no errors and verification passed
        return errors == 0 and verification_success


if __name__ == "__main__":
    success = asyncio.run(precompute_demo_caches())
    sys.exit(0 if success else 1)

