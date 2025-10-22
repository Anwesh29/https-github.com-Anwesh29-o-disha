"""
Script to seed colleges into the database.
This populates the colleges table with BPUT-affiliated engineering colleges.
"""

import asyncio
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import AsyncSessionLocal
from models.college import College


# Sample BPUT-affiliated colleges in Odisha
COLLEGES_DATA = [
    {
        "name": "College of Engineering and Technology (CET), Bhubaneswar",
        "bput_code": "CET001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "Veer Surendra Sai University of Technology (VSSUT), Burla",
        "bput_code": "VSSUT001",
        "city": "Burla",
        "district": "Sambalpur",
        "state": "Odisha",
        "subscription_tier": "enterprise"
    },
    {
        "name": "Gandhi Institute of Engineering and Technology (GIET), Gunupur",
        "bput_code": "GIET001",
        "city": "Gunupur",
        "district": "Rayagada",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "Silicon Institute of Technology, Bhubaneswar",
        "bput_code": "SIT001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "International Institute of Information Technology (IIIT), Bhubaneswar",
        "bput_code": "IIIT001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "enterprise"
    },
    {
        "name": "C.V. Raman College of Engineering, Bhubaneswar",
        "bput_code": "CVRCE001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "ITER, Siksha 'O' Anusandhan, Bhubaneswar",
        "bput_code": "ITER001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "enterprise"
    },
    {
        "name": "Centurion University of Technology and Management, Bhubaneswar",
        "bput_code": "CUTM001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "Trident Academy of Technology, Bhubaneswar",
        "bput_code": "TAT001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "basic"
    },
    {
        "name": "Aryan Institute of Engineering and Technology, Bhubaneswar",
        "bput_code": "AIET001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "basic"
    },
    {
        "name": "Indic Institute of Design and Research, Bhubaneswar",
        "bput_code": "IIDR001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "professional"
    },
    {
        "name": "Gandhi Engineering College, Bhubaneswar",
        "bput_code": "GEC001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "basic"
    },
    {
        "name": "Orissa Engineering College, Bhubaneswar",
        "bput_code": "OEC001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "basic"
    },
    {
        "name": "Capital Engineering College, Bhubaneswar",
        "bput_code": "CEC001",
        "city": "Bhubaneswar",
        "district": "Khordha",
        "state": "Odisha",
        "subscription_tier": "basic"
    },
    {
        "name": "Synergy Institute of Engineering and Technology, Dhenkanal",
        "bput_code": "SIET001",
        "city": "Dhenkanal",
        "district": "Dhenkanal",
        "state": "Odisha",
        "subscription_tier": "basic"
    }
]


async def seed_colleges():
    """Seed colleges into the database."""
    async with AsyncSessionLocal() as session:
        try:
            # Check if colleges already exist
            result = await session.execute(select(College))
            existing_colleges = result.scalars().all()
            
            if existing_colleges:
                print(f"Found {len(existing_colleges)} existing colleges in database")
                response = input("Do you want to add more colleges? (y/n): ")
                if response.lower() != 'y':
                    print("Skipping college seeding")
                    return
            
            # Get existing BPUT codes to avoid duplicates
            existing_codes = {c.bput_code for c in existing_colleges if c.bput_code}
            
            # Add new colleges
            added_count = 0
            for college_data in COLLEGES_DATA:
                if college_data["bput_code"] not in existing_codes:
                    college = College(**college_data)
                    session.add(college)
                    added_count += 1
                    print(f"Adding: {college_data['name']}")
                else:
                    print(f"Skipping (already exists): {college_data['name']}")
            
            await session.commit()
            print(f"\nSuccessfully added {added_count} colleges to database")
            
            # Display all colleges
            result = await session.execute(select(College).order_by(College.name))
            all_colleges = result.scalars().all()
            print(f"\nTotal colleges in database: {len(all_colleges)}")
            
        except Exception as e:
            print(f"Error seeding colleges: {e}")
            await session.rollback()
            raise


if __name__ == "__main__":
    print("Seeding colleges into database...")
    asyncio.run(seed_colleges())

