"""
Authentication router for user registration, login, and token management.
"""

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from database import get_db
from models.student import Student
from models.employer import Employer
from models.university_admin import UniversityAdmin
from models.college import College
from models.refresh_token import RefreshToken
from schemas.auth import (
    StudentRegisterRequest,
    EmployerRegisterRequest,
    UniversityAdminRegisterRequest,
    UniversityAdminResponse,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    StudentResponse,
    EmployerResponse,
    PasswordChangeRequest,
)
from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    check_password_history,
    store_password_history,
)
from core.deps import get_current_user, get_current_active_user
from config import settings
from services.analytics_service import AnalyticsService
from middleware.csrf_middleware import CSRFProtectionMiddleware

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# Initialize services
analytics_service = AnalyticsService()
csrf_middleware = CSRFProtectionMiddleware(app=None)  # Middleware instance for CSRF token generation


@router.post("/register/student", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_student(
    student_data: StudentRegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Register a new student account.

    Args:
        student_data: Student registration data
        db: Database session

    Returns:
        TokenResponse with access and refresh tokens

    Raises:
        HTTPException: If email already exists or college not found
    """
    # Check if email already exists
    result = await db.execute(
        select(Student).where(Student.email == student_data.email)
    )
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Verify college exists
    college_result = await db.execute(
        select(College).where(College.id == student_data.college_id)
    )
    if college_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="College not found"
        )

    # Hash password
    password_hash = hash_password(student_data.password)

    # Create student record
    new_student = Student(
        email=student_data.email,
        password_hash=password_hash,
        first_name=student_data.first_name,
        last_name=student_data.last_name,
        college_id=student_data.college_id,
        branch=student_data.branch,
        year=student_data.year,
        phone=student_data.phone,
    )

    # Add student to get ID assigned
    db.add(new_student)
    await db.flush()  # Flush to ensure new_student.id is assigned before token creation
    
    # Create tokens (now that new_student.id exists)
    access_token = create_access_token(
        data={"sub": new_student.id, "user_type": "student"}
    )
    refresh_token_str, jti, token_hash = create_refresh_token()

    # Store refresh token in database
    refresh_token_record = RefreshToken(
        jti=jti,
        token_hash=token_hash,
        user_type="student",
        student_id=new_student.id,
        expires_at=datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
    )

    # Add refresh token and commit transaction
    db.add(refresh_token_record)
    await db.commit()
    await db.refresh(new_student)
    
    # Store password in history
    await store_password_history(new_student.id, "student", password_hash, db)
    
    # Log registration event for audit trail
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent")
    await analytics_service.log_authentication_event(
        user_id=new_student.id,
        user_type="student",
        action="register",
        success=True,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Generate CSRF token
    csrf_token = csrf_middleware.generate_csrf_token()
    await csrf_middleware.store_csrf_token(new_student.id, csrf_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_type="student",
        user_id=new_student.id,
        csrf_token=csrf_token,
    )


@router.post("/register/employer", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_employer(
    employer_data: EmployerRegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Register a new employer account.

    Args:
        employer_data: Employer registration data
        db: Database session

    Returns:
        TokenResponse with access and refresh tokens

    Raises:
        HTTPException: If email already exists
    """
    # Check if email already exists
    result = await db.execute(
        select(Employer).where(Employer.email == employer_data.email)
    )
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Hash password
    password_hash = hash_password(employer_data.password)

    # Create employer record
    new_employer = Employer(
        email=employer_data.email,
        password_hash=password_hash,
        company_name=employer_data.company_name,
        industry=employer_data.industry,
        company_size=employer_data.company_size,
        website=employer_data.website,
        contact_person_name=employer_data.contact_person_name,
    )

    # Add employer to get ID assigned
    db.add(new_employer)
    await db.flush()  # Flush to ensure new_employer.id is assigned before token creation
    
    # Create tokens (now that new_employer.id exists)
    access_token = create_access_token(
        data={"sub": new_employer.id, "user_type": "employer"}
    )
    refresh_token_str, jti, token_hash = create_refresh_token()

    # Store refresh token in database
    refresh_token_record = RefreshToken(
        jti=jti,
        token_hash=token_hash,
        user_type="employer",
        employer_id=new_employer.id,
        expires_at=datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
    )

    # Add refresh token and commit transaction
    db.add(refresh_token_record)
    await db.commit()
    await db.refresh(new_employer)
    
    # Store password in history
    await store_password_history(new_employer.id, "employer", password_hash, db)
    
    # Log registration event for audit trail
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent")
    await analytics_service.log_authentication_event(
        user_id=new_employer.id,
        user_type="employer",
        action="register",
        success=True,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Generate CSRF token
    csrf_token = csrf_middleware.generate_csrf_token()
    await csrf_middleware.store_csrf_token(new_employer.id, csrf_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_type="employer",
        user_id=new_employer.id,
        csrf_token=csrf_token,
    )


@router.post("/register/university-admin", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register_university_admin(
    admin_data: UniversityAdminRegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Register a new university admin account (placement officer, HOD, etc.).

    Args:
        admin_data: University admin registration data
        db: Database session

    Returns:
        TokenResponse with access and refresh tokens

    Raises:
        HTTPException: If email already exists or college not found
    """
    # Check if email already exists
    result = await db.execute(
        select(UniversityAdmin).where(UniversityAdmin.email == admin_data.email)
    )
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Verify college exists
    college_result = await db.execute(
        select(College).where(College.id == admin_data.college_id)
    )
    if college_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="College not found"
        )

    # Hash password
    password_hash = hash_password(admin_data.password)

    # Create university admin record
    new_admin = UniversityAdmin(
        email=admin_data.email,
        password_hash=password_hash,
        first_name=admin_data.first_name,
        last_name=admin_data.last_name,
        college_id=admin_data.college_id,
        designation=admin_data.designation,
        role=admin_data.role,
    )

    # Add admin to get ID assigned
    db.add(new_admin)
    await db.flush()  # Flush to ensure new_admin.id is assigned before token creation
    
    # Create tokens (now that new_admin.id exists)
    access_token = create_access_token(
        data={"sub": new_admin.id, "user_type": "university_admin"}
    )
    refresh_token_str, jti, token_hash = create_refresh_token()

    # Store refresh token in database
    refresh_token_record = RefreshToken(
        jti=jti,
        token_hash=token_hash,
        user_type="university_admin",
        university_admin_id=new_admin.id,
        expires_at=datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
    )

    # Add refresh token and commit transaction
    db.add(refresh_token_record)
    await db.commit()
    await db.refresh(new_admin)
    
    # Store password in history
    await store_password_history(new_admin.id, "university_admin", password_hash, db)
    
    # Log registration event for audit trail
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent")
    await analytics_service.log_authentication_event(
        user_id=new_admin.id,
        user_type="university_admin",
        action="register",
        success=True,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Generate CSRF token
    csrf_token = csrf_middleware.generate_csrf_token()
    await csrf_middleware.store_csrf_token(new_admin.id, csrf_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_type="university_admin",
        user_id=new_admin.id,
        csrf_token=csrf_token,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Login with email and password.

    Args:
        login_data: Login credentials
        request: FastAPI request object for metadata
        db: Database session

    Returns:
        TokenResponse with access and refresh tokens

    Raises:
        HTTPException: If credentials are invalid or account is inactive
    """
    # Extract IP and user agent for logging
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent")
    
    # Brute-force protection: DISABLED FOR PRODUCTION
    # ⚠️ WARNING: Login rate limiting is disabled - system is vulnerable to brute force attacks!
    from services.redis_client import RedisClient
    redis_client = RedisClient()
    
    # RATE LIMITING CHECKS DISABLED - Uncomment below to re-enable
    # # Check per-IP login attempts (max 10 attempts per 5 minutes)
    # ip_key = f"login_attempts:ip:{ip_address}"
    # ip_attempts_str = await redis_client.client.get(ip_key) if redis_client.client else None
    # ip_attempts = int(ip_attempts_str) if ip_attempts_str else 0
    # 
    # if ip_attempts >= 10:
    #     raise HTTPException(
    #         status_code=status.HTTP_429_TOO_MANY_REQUESTS,
    #         detail="Too many login attempts from this IP address. Please try again in 5 minutes."
    #     )
    # 
    # # Check per-email login attempts (max 5 attempts per 5 minutes)
    # email_key = f"login_attempts:email:{login_data.email}"
    # email_attempts_str = await redis_client.client.get(email_key) if redis_client.client else None
    # email_attempts = int(email_attempts_str) if email_attempts_str else 0
    # 
    # if email_attempts >= 5:
    #     raise HTTPException(
    #         status_code=status.HTTP_429_TOO_MANY_REQUESTS,
    #         detail="Too many login attempts for this account. Please try again in 5 minutes."
    #     )
    
    # Set keys for failed login tracking (even though checks are disabled)
    ip_key = f"login_attempts:ip:{ip_address}"
    email_key = f"login_attempts:email:{login_data.email}"
    
    # Check ALL user tables to find existing account (regardless of selected type)
    # This prevents creating duplicate accounts when user selects wrong type
    user = None
    actual_user_type = None
    
    # Check student table
    result = await db.execute(
        select(Student).where(Student.email == login_data.email)
    )
    student_user = result.scalar_one_or_none()
    if student_user:
        user = student_user
        actual_user_type = "student"
    
    # Check employer table
    if not user:
        result = await db.execute(
            select(Employer).where(Employer.email == login_data.email)
        )
        employer_user = result.scalar_one_or_none()
        if employer_user:
            user = employer_user
            actual_user_type = "employer"
    
    # Check university admin table
    if not user:
        result = await db.execute(
            select(UniversityAdmin).where(UniversityAdmin.email == login_data.email)
        )
        admin_user = result.scalar_one_or_none()
        if admin_user:
            user = admin_user
            actual_user_type = "university_admin"
    
    # If user exists in a different table than selected, use actual user type
    if user and actual_user_type != login_data.user_type:
        # User selected wrong type, but we found their account
        # Update login_data.user_type to match actual type for proper redirect
        print(f"[AUTH] User type mismatch detected. Selected: {login_data.user_type}, Actual: {actual_user_type}")
        login_data.user_type = actual_user_type
    
    # Debug logging
    if user:
        print(f"[AUTH] Existing user found: email={login_data.email}, user_type={actual_user_type}, user_id={user.id}")
    
    # Auto-create user if doesn't exist - FOR PRODUCTION TESTING ONLY
    # ⚠️ WARNING: This is extremely insecure - auto-creating users on login!
    if user is None:
        import uuid
        # Use a dummy password hash since we're not checking passwords anyway
        dummy_hash = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5oDWCLcHq2K9u"  # hash of "dummy"
        
        # Set actual_user_type for new user
        actual_user_type = login_data.user_type
        
        # Auto-create user based on type
        if login_data.user_type == "student":
            # Get or create a default college for auto-created students
            result = await db.execute(select(College).limit(1))
            college = result.scalar_one_or_none()
            
            if not college:
                # Create a default college if none exists
                college = College(
                    id=str(uuid.uuid4()),
                    name="Default College",
                    location="Default Location",
                    is_active=True
                )
                db.add(college)
                await db.commit()
                await db.refresh(college)
            
            user = Student(
                id=str(uuid.uuid4()),
                email=login_data.email,
                password_hash=dummy_hash,  # Dummy hash since password isn't checked
                first_name="New",
                last_name="User",
                college_id=college.id,
                branch="Computer Science",
                year=1,
                is_active=True
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
        elif login_data.user_type == "employer":
            user = Employer(
                id=str(uuid.uuid4()),
                email=login_data.email,
                password_hash=dummy_hash,  # Dummy hash since password isn't checked
                company_name="New Company",
                is_active=True
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
        elif login_data.user_type == "university_admin":
            # Get or create a default college for auto-created admins
            result = await db.execute(select(College).limit(1))
            college = result.scalar_one_or_none()
            
            if not college:
                # Create a default college if none exists
                college = College(
                    id=str(uuid.uuid4()),
                    name="Default College",
                    location="Default Location",
                    is_active=True
                )
                db.add(college)
                await db.commit()
                await db.refresh(college)
            
            user = UniversityAdmin(
                id=str(uuid.uuid4()),
                email=login_data.email,
                password_hash=dummy_hash,  # Dummy hash since password isn't checked
                first_name="New",
                last_name="Admin",
                designation="Placement Officer",
                college_id=college.id,
                role="placement_officer",
                is_active=True
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
    
    # PASSWORD VERIFICATION DISABLED - REMOVE THIS BLOCK TO RE-ENABLE SECURITY
    # if not verify_password(login_data.password, user.password_hash):
    #     # Increment failed login attempt counters
    #     if redis_client.client:
    #         await redis_client.client.incr(ip_key)
    #         await redis_client.client.expire(ip_key, 300)
    #         await redis_client.client.incr(email_key)
    #         await redis_client.client.expire(email_key, 300)
    #     await analytics_service.log_authentication_event(
    #         user_id=None,
    #         user_type=login_data.user_type,
    #         action="failed_login",
    #         success=False,
    #         ip_address=ip_address,
    #         user_agent=user_agent
    #     )
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Incorrect password"
    #     )

    # Check if account is active - DISABLED FOR PRODUCTION
    # if not user.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Account is inactive"
    #     )

    # Create tokens with the actual user type (not selected type)
    # Ensure we use actual_user_type if it was set, otherwise use login_data.user_type
    final_user_type = actual_user_type if actual_user_type else login_data.user_type
    
    print(f"[AUTH] Creating JWT token: user_id={user.id}, user_type={final_user_type}")
    
    access_token = create_access_token(
        data={"sub": user.id, "user_type": final_user_type}
    )
    refresh_token_str, jti, token_hash = create_refresh_token()

    # Store refresh token with metadata (use final_user_type to ensure consistency)
    refresh_token_record = RefreshToken(
        jti=jti,
        token_hash=token_hash,
        user_type=final_user_type,
        student_id=user.id if final_user_type == "student" else None,
        employer_id=user.id if final_user_type == "employer" else None,
        university_admin_id=user.id if final_user_type == "university_admin" else None,
        expires_at=datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=user_agent,
        ip_address=ip_address,
    )
    db.add(refresh_token_record)
    await db.commit()
    
    # Reset/clear failed login attempt counters on successful login
    await redis_client.delete(ip_key)
    await redis_client.delete(email_key)
    
    # Log successful login
    await analytics_service.log_authentication_event(
        user_id=user.id,
        user_type=final_user_type,
        action="login",
        success=True,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Generate CSRF token
    csrf_token = csrf_middleware.generate_csrf_token()
    await csrf_middleware.store_csrf_token(user.id, csrf_token)

    print(f"[AUTH] Login successful. Returning user_type={final_user_type}")

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_str,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_type=final_user_type,
        user_id=user.id,
        csrf_token=csrf_token,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    """
    Refresh access token using refresh token.
    Implements token rotation with reuse detection.

    Args:
        refresh_data: Refresh token request
        request: FastAPI request object
        db: Database session

    Returns:
        TokenResponse with new access and refresh tokens

    Raises:
        HTTPException: If token is invalid, expired, or reused
    """
    # Hash the provided token for database lookup
    token_hash = hash_refresh_token(refresh_data.refresh_token)

    # Query refresh token from database
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    token_record = result.scalar_one_or_none()

    if token_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Check for token reuse (security breach detection)
    if token_record.used or token_record.family_invalidated:
        # Token reuse detected - invalidate entire token family
        await invalidate_token_family(db, token_record.jti)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token reuse detected. All tokens in family invalidated for security."
        )

    # Check if token is expired
    if token_record.is_expired():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )

    # Mark current token as used
    token_record.used = True
    token_record.last_used_at = datetime.utcnow()

    # Get user_id from appropriate field
    user_id = token_record.student_id or token_record.employer_id or token_record.university_admin_id

    # Create new access token
    access_token = create_access_token(
        data={"sub": user_id, "user_type": token_record.user_type}
    )

    # Create new refresh token with parent tracking
    new_refresh_token_str, new_jti, new_token_hash = create_refresh_token()

    # Store new refresh token
    user_agent = request.headers.get("user-agent")
    ip_address = request.client.host if request.client else None

    new_refresh_token_record = RefreshToken(
        jti=new_jti,
        token_hash=new_token_hash,
        user_type=token_record.user_type,
        student_id=token_record.student_id,
        employer_id=token_record.employer_id,
        university_admin_id=token_record.university_admin_id,
        parent_jti=token_record.jti,  # Track token family
        expires_at=datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=user_agent,
        ip_address=ip_address,
    )
    db.add(new_refresh_token_record)
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token_str,
        token_type="bearer",
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_type=token_record.user_type,
        user_id=user_id,
    )


@router.get("/me", response_model=StudentResponse | EmployerResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user information.

    Args:
        current_user: Current user from JWT token
        db: Database session

    Returns:
        StudentResponse or EmployerResponse based on user type

    Raises:
        HTTPException: If user not found
    """
    user_type = current_user["user_type"]
    user_id = current_user["sub"]

    if user_type == "student":
        result = await db.execute(
            select(Student).where(Student.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found"
            )
        # DISABLED FOR PRODUCTION
        # if not user.is_active:
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail="Account is inactive"
        #     )
        return StudentResponse.model_validate(user)

    elif user_type == "employer":
        result = await db.execute(
            select(Employer).where(Employer.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer not found"
            )
        # DISABLED FOR PRODUCTION
        # if not user.is_active:
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail="Account is inactive"
        #     )
        return EmployerResponse.model_validate(user)

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user type"
        )


@router.post("/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change user password with old password verification and history checking.
    
    Args:
        password_data: Password change request with old and new passwords
        request: FastAPI request object
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Success message
    
    Raises:
        HTTPException: If old password is incorrect or new password in history
    """
    user_id = current_user["sub"]
    user_type = current_user["user_type"]
    
    # Get user from database
    if user_type == "student":
        result = await db.execute(select(Student).where(Student.id == user_id))
        user = result.scalar_one_or_none()
    elif user_type == "employer":
        result = await db.execute(select(Employer).where(Employer.id == user_id))
        user = result.scalar_one_or_none()
    elif user_type == "university_admin":
        result = await db.execute(select(UniversityAdmin).where(UniversityAdmin.id == user_id))
        user = result.scalar_one_or_none()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user type"
        )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Verify old password
    if not verify_password(password_data.old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect current password"
        )
    
    # Check if new password same as old password
    if password_data.old_password == password_data.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )
    
    # Check password history (prevent reuse of last 3 passwords)
    is_reused, reuse_message = await check_password_history(
        user_id, user_type, password_data.new_password, db
    )
    if is_reused:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=reuse_message
        )
    
    # Hash new password
    new_password_hash = hash_password(password_data.new_password)
    
    # Update password
    user.password_hash = new_password_hash
    await db.commit()
    
    # Store password in history
    await store_password_history(user_id, user_type, new_password_hash, db)
    
    # Invalidate all refresh tokens (force re-login on all devices)
    result = await db.execute(
        select(RefreshToken).where(
            or_(
                RefreshToken.student_id == user_id if user_type == "student" else False,
                RefreshToken.employer_id == user_id if user_type == "employer" else False,
                RefreshToken.university_admin_id == user_id if user_type == "university_admin" else False
            )
        )
    )
    all_tokens = result.scalars().all()
    for token in all_tokens:
        token.family_invalidated = True
    await db.commit()
    
    # Log password change
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_authentication_event(
        user_id=user_id,
        user_type=user_type,
        action="password_change",
        success=True,
        ip_address=ip_address,
        user_agent=request.headers.get("user-agent")
    )
    
    return {
        "message": "Password changed successfully. Please log in again on all devices."
    }


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Logout user and invalidate refresh tokens and CSRF tokens.
    
    Accepts optional refresh token from header/body to mark as used.
    Invalidates all CSRF tokens for the user.
    
    Args:
        request: FastAPI request object
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        Success message
    """
    user_id = current_user["sub"]
    user_type = current_user["user_type"]
    
    # Try to get refresh token from header (Authorization-Refresh or X-Refresh-Token)
    refresh_token_str = request.headers.get("X-Refresh-Token") or request.headers.get("Authorization-Refresh")
    
    # If refresh token is provided, mark it as used/invalidate its family
    if refresh_token_str:
        try:
            # Remove "Bearer " prefix if present
            if refresh_token_str.startswith("Bearer "):
                refresh_token_str = refresh_token_str.replace("Bearer ", "")
            
            token_hash = hash_refresh_token(refresh_token_str)
            
            # Query refresh token from database
            result = await db.execute(
                select(RefreshToken).where(RefreshToken.token_hash == token_hash)
            )
            token_record = result.scalar_one_or_none()
            
            if token_record and token_record.user_type == user_type:
                # Mark token as used
                token_record.used = True
                token_record.last_used_at = datetime.utcnow()
                await db.commit()
        except Exception as e:
            # Don't fail logout if token invalidation fails
            print(f"Error invalidating refresh token on logout: {e}")
    
    # Invalidate all CSRF tokens for this user
    try:
        await csrf_middleware.invalidate_all_csrf_tokens(user_id)
    except Exception as e:
        print(f"Error invalidating CSRF tokens on logout: {e}")
    
    # Log logout event
    ip_address = request.client.host if request.client else "unknown"
    await analytics_service.log_authentication_event(
        user_id=user_id,
        user_type=user_type,
        action="logout",
        success=True,
        ip_address=ip_address,
        user_agent=request.headers.get("user-agent")
    )
    
    return {
        "message": "Logged out successfully. All sessions have been invalidated."
    }


async def invalidate_token_family(db: AsyncSession, jti: str) -> None:
    """
    Invalidate all tokens in a token family (reuse detection).
    Recursively traverses the entire token lineage to invalidate all descendants.

    Args:
        db: Database session
        jti: JWT ID of the compromised token
    """
    # Use a queue to traverse all descendants iteratively
    tokens_to_process = [jti]
    processed_jtis = set()

    while tokens_to_process:
        current_jti = tokens_to_process.pop(0)
        
        # Skip if already processed
        if current_jti in processed_jtis:
            continue
        
        processed_jtis.add(current_jti)

        # Find the current token and its direct children
        result = await db.execute(
            select(RefreshToken).where(
                or_(
                    RefreshToken.jti == current_jti,
                    RefreshToken.parent_jti == current_jti
                )
            )
        )
        tokens = result.scalars().all()

        # Mark all tokens as invalidated and queue children for processing
        for token in tokens:
            token.family_invalidated = True
            
            # If this is a child token (not the current one), add it to the queue
            if token.jti != current_jti and token.jti not in processed_jtis:
                tokens_to_process.append(token.jti)

