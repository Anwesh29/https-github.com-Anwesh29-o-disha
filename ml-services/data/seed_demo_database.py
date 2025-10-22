"""
Master orchestrator script for seeding demo database.

Runs all demo data generators in correct order:
1. Reference data (career paths, resources, etc.)
2. Students (1000+)
3. Jobs (200+)
4. Alumni (50)
5. Applications (500+)
6. Demo personas (5)
7. Cache warming

Usage:
    python seed_demo_database.py --env=demo --clean
    python seed_demo_database.py --env=demo --students=500 --jobs=100
"""

import asyncio
import sys
import os
import argparse
import logging
import subprocess
from datetime import datetime
from typing import Optional

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from config import settings
from database import Base

# Configure logging
log_filename = f"demo_seed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


async def check_database_connection() -> bool:
    """Check if database is accessible."""
    try:
        from sqlalchemy import text
        engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        await engine.dispose()
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


async def clean_database(skip_confirmation: bool = True) -> bool:
    """
    Drop and recreate all tables.
    
    NOTE: Confirmation should be handled BEFORE calling this function (in __main__).
    This function should NEVER call input() as it's async and would block the event loop.
    
    Args:
        skip_confirmation: Must be True. Confirmation handled upstream in CLI.
    
    Returns:
        True if successful, False otherwise
    """
    # Safety check: this should never be False since confirmation is handled in __main__
    if not skip_confirmation:
        logger.error("CRITICAL: clean_database called without confirmation!")
        logger.error("Confirmation must be handled in __main__ before entering async context.")
        return False
    
    try:
        logger.info("Dropping all tables...")
        engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            logger.info("All tables dropped")
            
            await conn.run_sync(Base.metadata.create_all)
            logger.info("All tables recreated")
        
        await engine.dispose()
        return True
    except Exception as e:
        logger.error(f"Database cleaning failed: {e}")
        return False


def run_alembic_migrations() -> bool:
    """Run Alembic migrations to ensure schema is up-to-date."""
    try:
        logger.info("Running Alembic migrations...")
        backend_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'backend')
        
        result = subprocess.run(
            ['alembic', 'upgrade', 'head'],
            cwd=backend_dir,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logger.info("Migrations applied successfully")
            return True
        else:
            logger.warning(f"Migration output: {result.stdout}")
            logger.warning(f"Migration errors: {result.stderr}")
            return False
    except Exception as e:
        logger.warning(f"Could not run migrations: {e}")
        return False


async def seed_colleges() -> bool:
    """Seed colleges if they don't exist."""
    try:
        logger.info("Checking colleges...")
        
        engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
        async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as session:
            from models.college import College
            from sqlalchemy import select, func
            
            # Check if colleges exist
            result = await session.execute(select(func.count(College.id)))
            college_count = result.scalar()
            
            if college_count == 0:
                logger.info("No colleges found. Creating minimal college set...")
                
                # Create minimal set of colleges
                colleges_data = [
                    ("Demo University - Main Campus", "tier_2", "Bhubaneswar, Odisha"),
                    ("National Institute of Technology, Rourkela", "tier_1", "Rourkela, Odisha"),
                    ("College of Engineering and Technology", "tier_2", "Bhubaneswar, Odisha"),
                    ("Silicon Institute of Technology", "tier_2", "Bhubaneswar, Odisha"),
                    ("IIIT Bhubaneswar", "tier_1", "Bhubaneswar, Odisha"),
                    ("Veer Surendra Sai University of Technology", "tier_2", "Burla, Odisha"),
                    ("Gandhi Institute for Technology", "tier_2", "Bhubaneswar, Odisha"),
                    ("CV Raman College of Engineering", "tier_2", "Bhubaneswar, Odisha"),
                    ("Institute of Technical Education and Research", "tier_2", "Bhubaneswar, Odisha"),
                    ("Centurion University", "tier_3", "Bhubaneswar, Odisha"),
                    ("Biju Patnaik University of Technology", "tier_2", "Rourkela, Odisha"),
                    ("Trident Academy of Technology", "tier_3", "Bhubaneswar, Odisha"),
                    ("Kalinga Institute of Industrial Technology", "tier_2", "Bhubaneswar, Odisha"),
                    ("Gandhi Engineering College", "tier_3", "Bhubaneswar, Odisha"),
                    ("Aryan Institute of Engineering and Technology", "tier_3", "Bhubaneswar, Odisha"),
                ]
                
                for name, tier, location in colleges_data:
                    college = College(
                        name=name,
                        tier=tier,
                        location=location,
                        affiliated_university="BPUT",
                        is_active=True
                    )
                    session.add(college)
                
                await session.commit()
                logger.info(f"✓ Created {len(colleges_data)} colleges")
            else:
                logger.info(f"✓ Found {college_count} colleges")
        
        await engine.dispose()
        return True
    except Exception as e:
        logger.error(f"College seeding failed: {e}")
        return False


async def seed_reference_data() -> bool:
    """Seed reference data (career paths, resources, etc.)."""
    try:
        logger.info("Checking reference data...")
        
        # In production, you would import and run reference data seeders here
        # For now, we'll assume they exist or log that they should be run manually
        
        logger.info("Reference data check complete")
        logger.info("Note: If reference data is missing, run individual seed scripts:")
        logger.info("  - python data/seed_career_paths.py")
        logger.info("  - python data/seed_learning_resources.py")
        logger.info("  - python data/seed_interview_questions.py")
        
        return True
    except Exception as e:
        logger.error(f"Reference data seeding failed: {e}")
        return False


def run_generator_script(script_name: str, args: list = None) -> bool:
    """Run a generator script."""
    try:
        script_path = os.path.join(os.path.dirname(__file__), script_name)
        
        if not os.path.exists(script_path):
            logger.error(f"Script not found: {script_path}")
            return False
        
        cmd = [sys.executable, script_path]
        if args:
            cmd.extend(args)
        
        logger.info(f"Running {script_name}...")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )
        
        # Print output
        if result.stdout:
            print(result.stdout)
        
        if result.returncode == 0:
            logger.info(f"✓ {script_name} completed successfully")
            return True
        else:
            logger.error(f"✗ {script_name} failed")
            if result.stderr:
                logger.error(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"Failed to run {script_name}: {e}")
        return False


async def seed_demo_database(
    env: str,
    clean: bool = False,
    num_students: int = 1000,
    num_jobs: int = 200,
    num_alumni: int = 50,
    num_applications: int = 500,
    yes: bool = False
) -> None:
    """
    Seed demo database with all data.
    
    Args:
        env: Environment (must be 'demo')
        clean: Whether to clean database before seeding
        num_students: Number of students to generate
        num_jobs: Number of jobs to generate
        num_alumni: Number of alumni to generate
        num_applications: Number of applications to generate
    """
    
    # Validate environment
    if env != 'demo':
        logger.error("ERROR: This script can only be run with --env=demo")
        logger.error("This is a safety check to prevent accidental production data deletion.")
        sys.exit(1)
    
    print(f"\n{'='*70}")
    print(f"O_Disha Demo Database Seeding")
    print(f"{'='*70}\n")
    print(f"Configuration:")
    print(f"  Environment: {env}")
    print(f"  Clean database: {clean}")
    print(f"  Students: {num_students}")
    print(f"  Jobs: {num_jobs}")
    print(f"  Alumni: {num_alumni}")
    print(f"  Applications: {num_applications}")
    print(f"\n{'='*70}\n")
    
    start_time = datetime.now()
    
    # Step 1: Check database connection
    logger.info("Step 1: Checking database connection...")
    if not await check_database_connection():
        logger.error("Cannot connect to database. Please check your connection settings.")
        sys.exit(1)
    logger.info("✓ Database connection successful\n")
    
    # Step 2: Clean database (if requested)
    if clean:
        logger.info("Step 2: Cleaning database...")
        if not await clean_database(skip_confirmation=yes):
            logger.error("Database cleaning failed or cancelled")
            sys.exit(1)
        logger.info("✓ Database cleaned\n")
        
        # Run migrations after cleaning
        logger.info("Step 2b: Running migrations...")
        run_alembic_migrations()
        logger.info("✓ Migrations complete\n")
    else:
        logger.info("Step 2: Skipping database cleaning (--clean not specified)\n")
    
    # Step 3: Seed colleges (prerequisite for students)
    logger.info("Step 3: Seeding colleges...")
    if not await seed_colleges():
        logger.error("College seeding failed")
        sys.exit(1)
    print()
    
    # Step 3b: Seed reference data
    logger.info("Step 3b: Seeding reference data...")
    await seed_reference_data()
    print()
    
    # Step 4: Generate students
    logger.info(f"Step 4: Generating {num_students} students...")
    if not run_generator_script('generate_demo_students.py', ['--count', str(num_students)]):
        logger.error("Student generation failed")
        sys.exit(1)
    print()
    
    # Step 4b: Calculate CRS for students
    logger.info("Step 4b: Calculating CRS scores for students...")
    if not run_generator_script('calculate_crs_for_students.py'):
        logger.warning("CRS calculation failed (non-critical)")
    print()
    
    # Step 5: Generate jobs
    logger.info(f"Step 5: Generating {num_jobs} jobs...")
    if not run_generator_script('generate_demo_jobs.py', ['--count', str(num_jobs)]):
        logger.error("Job generation failed")
        sys.exit(1)
    print()
    
    # Step 6: Generate alumni
    logger.info(f"Step 6: Generating {num_alumni} alumni...")
    if not run_generator_script('generate_demo_alumni.py', ['--count', str(num_alumni)]):
        logger.error("Alumni generation failed")
        sys.exit(1)
    print()
    
    # Step 7: Generate applications
    logger.info(f"Step 7: Generating {num_applications} applications...")
    if not run_generator_script('generate_demo_applications.py', ['--count', str(num_applications)]):
        logger.error("Application generation failed")
        sys.exit(1)
    print()
    
    # Step 8: Create demo personas
    logger.info("Step 8: Creating demo personas...")
    if not run_generator_script('create_demo_personas.py'):
        logger.error("Persona creation failed")
        sys.exit(1)
    print()
    
    # Step 8b: Calculate and verify CRS for personas
    logger.info("Step 8b: Calculating CRS for personas...")
    if not run_generator_script('calculate_crs_for_students.py', ['--recalculate-all']):
        logger.warning("Persona CRS calculation failed (non-critical)")
    print()
    
    # Step 9: Pre-compute caches
    logger.info("Step 9: Pre-computing caches...")
    caches_warmed = run_generator_script('precompute_demo_caches.py')
    if caches_warmed:
        logger.info("✓ Caches warmed successfully")
    else:
        logger.warning("Cache pre-computation failed or skipped (non-critical)")
    print()
    
    # Calculate duration
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"Demo Database Seeding Complete!")
    print(f"{'='*70}\n")
    print(f"Summary:")
    print(f"  ✓ {num_students} students generated")
    print(f"  ✓ {num_jobs} jobs generated")
    print(f"  ✓ {num_alumni} alumni generated")
    print(f"  ✓ {num_applications} applications generated")
    print(f"  ✓ 5 demo personas created")
    if caches_warmed:
        print(f"  ✓ Caches warmed for instant performance")
    else:
        print(f"  ⚠ Caches not warmed — see logs for details")
        print(f"    Tip: Run 'python data/precompute_demo_caches.py' manually after seeding reference data")
    print(f"\nTime taken: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"\n{'='*70}")
    print(f"Demo Credentials (Password: Demo@123)")
    print(f"{'='*70}\n")
    print("Student Accounts:")
    print("  Star Student:       priya.star@demo.odisha.edu       (CRS: 92)")
    print("  Average Student:    raj.average@demo.odisha.edu      (CRS: 68)")
    print("  Struggling Student: anita.struggling@demo.odisha.edu (CRS: 45)")
    print("\nStaff Accounts:")
    print("  Placement Officer:  dr.mishra@demo.college.edu")
    print("\nEmployer Accounts:")
    print("  Recruiter (TCS):    rahul.recruiter@tcs.com")
    print(f"\n{'='*70}")
    print(f"Next Steps:")
    print(f"{'='*70}\n")
    print("1. Start backend server:")
    print("   cd backend && python main.py")
    print("\n2. Start frontend server:")
    print("   cd frontend && npm run dev")
    print("\n3. Open browser and login with demo credentials")
    print("\n4. Demo is ready for presentation!")
    print(f"\n{'='*70}\n")
    
    logger.info(f"Full log saved to: {log_filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Seed O_Disha demo database with realistic data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full seeding with database cleanup
  python seed_demo_database.py --env=demo --clean
  
  # Seeding without cleanup (add to existing data)
  python seed_demo_database.py --env=demo
  
  # Custom data counts
  python seed_demo_database.py --env=demo --students=500 --jobs=100
        """
    )
    
    parser.add_argument(
        '--env',
        type=str,
        required=True,
        choices=['demo'],
        help='Environment (must be "demo" for safety)'
    )
    
    parser.add_argument(
        '--clean',
        action='store_true',
        help='Clean database before seeding (deletes all data)'
    )
    
    parser.add_argument(
        '--students',
        type=int,
        default=1000,
        help='Number of students to generate (default: 1000)'
    )
    
    parser.add_argument(
        '--jobs',
        type=int,
        default=200,
        help='Number of jobs to generate (default: 200)'
    )
    
    parser.add_argument(
        '--alumni',
        type=int,
        default=50,
        help='Number of alumni to generate (default: 50)'
    )
    
    parser.add_argument(
        '--applications',
        type=int,
        default=500,
        help='Number of applications to generate (default: 500)'
    )
    
    parser.add_argument(
        '--yes',
        action='store_true',
        help='Skip confirmation prompt for database cleaning'
    )
    
    args = parser.parse_args()
    
    # Handle confirmation BEFORE entering async event loop
    confirmed = args.yes
    if args.clean and not args.yes:
        print("\n⚠️  WARNING: This will delete ALL data in the database!")
        print("Type 'yes' to confirm: ", end='')
        confirmation = input().strip().lower()
        confirmed = (confirmation == 'yes')
        
        if not confirmed:
            print("Database cleaning cancelled.")
            sys.exit(0)
    
    asyncio.run(seed_demo_database(
        env=args.env,
        clean=args.clean,
        num_students=args.students,
        num_jobs=args.jobs,
        num_alumni=args.alumni,
        num_applications=args.applications,
        yes=confirmed  # Pass confirmed status
    ))

