"""
Colleges router for listing available colleges.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import logging

from database import get_db
from models.college import College
from schemas.college import CollegeResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/colleges", tags=["Colleges"])


@router.get("", response_model=List[CollegeResponse])
async def get_colleges(
    db: AsyncSession = Depends(get_db)
):
    """
    Get all available colleges.
    
    Returns a list of all colleges in the system for selection during signup.
    No authentication required as this is used on the public signup page.
    """
    try:
        result = await db.execute(
            select(College).order_by(College.name)
        )
        colleges = result.scalars().all()
        
        logger.info(f"Retrieved {len(colleges)} colleges")
        return colleges
        
    except Exception as e:
        logger.error(f"Error fetching colleges: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch colleges"
        )

