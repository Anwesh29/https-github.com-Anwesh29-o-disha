"""
Calculate CRS scores for all students in the database.

This script computes the Career Readiness Score for students who don't have one
or whose score needs to be recalculated. It processes students in batches to avoid
long transactions.
"""

import asyncio
import sys
import os
import argparse
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from models.student import Student
from services.crs_calculator import CRSCalculator
from config import settings


async def calculate_crs_for_students(
    recalculate_all: bool = False,
    batch_size: int = 50
) -> None:
    """
    Calculate CRS scores for students.
    
    Args:
        recalculate_all: If True, recalculate for all students. If False, only calculate for students without a score.
        batch_size: Number of students to process in each batch
    """
    print(f"\n{'='*60}")
    print(f"Calculating CRS Scores for Students")
    print(f"{'='*60}\n")
    print(f"Mode: {'Recalculate all' if recalculate_all else 'Calculate missing only'}")
    print(f"Batch size: {batch_size}\n")
    
    # Create async engine and session
    engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    # Initialize CRS calculator
    crs_calculator = CRSCalculator()
    
    async with async_session() as session:
        # Query students based on mode
        if recalculate_all:
            result = await session.execute(
                select(Student.id)
            )
        else:
            result = await session.execute(
                select(Student.id).where(
                    (Student.career_readiness_score == None) | 
                    (Student.career_readiness_score == 0)
                )
            )
        
        student_ids = [row[0] for row in result.fetchall()]
        
        if not student_ids:
            print("No students found to process.")
            return
        
        print(f"Found {len(student_ids)} students to process\n")
        
        processed = 0
        updated = 0
        errors = 0
        
        # Process in batches
        for i in range(0, len(student_ids), batch_size):
            batch_ids = student_ids[i:i + batch_size]
            
            # Fetch students with relationships
            result = await session.execute(
                select(Student)
                .where(Student.id.in_(batch_ids))
                .options(
                    selectinload(Student.skills),
                    selectinload(Student.certifications),
                    selectinload(Student.projects)
                )
            )
            students = result.scalars().all()
            
            for student in students:
                try:
                    # Calculate CRS
                    crs_data = crs_calculator.calculate_crs(student)
                    
                    # Update student's CRS
                    student.career_readiness_score = crs_data['overall_score']
                    
                    updated += 1
                    
                except Exception as e:
                    print(f"✗ Error calculating CRS for student {student.id}: {e}")
                    errors += 1
                
                processed += 1
            
            # Commit batch
            await session.commit()
            
            # Progress logging
            print(f"Processed {processed}/{len(student_ids)} students (updated: {updated}, errors: {errors})...")
        
        print(f"\n{'='*60}")
        print(f"CRS Calculation Complete!")
        print(f"{'='*60}\n")
        print(f"Summary:")
        print(f"  Total processed: {processed}")
        print(f"  Successfully updated: {updated}")
        print(f"  Errors: {errors}")
        print(f"\n{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Calculate CRS scores for O_Disha students')
    parser.add_argument(
        '--recalculate-all',
        action='store_true',
        help='Recalculate CRS for all students (default: only calculate missing)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=50,
        help='Number of students to process in each batch (default: 50)'
    )
    
    args = parser.parse_args()
    
    asyncio.run(calculate_crs_for_students(
        recalculate_all=args.recalculate_all,
        batch_size=args.batch_size
    ))

