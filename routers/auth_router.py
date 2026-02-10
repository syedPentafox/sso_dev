from datetime import timedelta, datetime, timezone
from fastapi import APIRouter, Depends, status, Header
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from database_toolkit.db_utility import get_db
from database_toolkit.orm_models.orm_models import User, Role, UserSessionHistory
from custom_datatypes.user_schema import UserSignUp, UserResponse, UserLogin, Token
from utils.security import get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from utils.response_utils import success_response, error_response
from utils.auth_helper import verify_token

router = APIRouter(prefix="/api", tags=["Auth"])

@router.post("/login")
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        # 1. Verify User
        result = await db.execute(select(User).options(selectinload(User.role)).where(User.email == login_data.email))
        user = result.scalar_one_or_none() # type: User
        
        if not user or not verify_password(login_data.password, user.hashed_password):
            return error_response(message="Incorrect email or password", status_code=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
             return error_response(message="Inactive user", status_code=status.HTTP_400_BAD_REQUEST)

        # 2. Create Session History
        new_session = UserSessionHistory(
            user_id=user.id,
            long_lat=login_data.lon_lat
        )
        db.add(new_session)
        await db.commit()
        await db.refresh(new_session)
        
        # 3. Create JWT Token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        # Session ID is invalidation is not required, only logging
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role.role_code},
            expires_delta=access_token_expires
        )
        
        # Get user response object
        user_response = UserResponse(
            id=user.id,
            name=user.name,
            email=user.email,
            mobile=user.mobile,
            role_code=user.role.role_code,
            is_active=user.is_active
        )
        
        response_data = {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user_response.model_dump()
        }

        return success_response(data=response_data, message="Login successful")

    except Exception as e:
        return error_response(message=f"An error occurred during login: {str(e)}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/logout")
async def logout(
    user_id: str = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    try:
        if user_id:
            # Find the latest open session for this user and close it
            stmt = (
                select(UserSessionHistory)
                .where(UserSessionHistory.user_id == int(user_id))
                .where(UserSessionHistory.logged_out_at.is_(None))
                .order_by(UserSessionHistory.loggedin_at.desc())
                .limit(1)
            )
            result = await db.execute(stmt)
            session = result.scalar_one_or_none()
            
            if session:
                session.logged_out_at = datetime.now(timezone.utc)
                await db.commit()
        
        return success_response(message="Successfully logged out")

    except Exception as e:
         return error_response(message=f"An error occurred during logout: {str(e)}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/sign-up")
async def sign_up(user_data: UserSignUp, db: AsyncSession = Depends(get_db)):
    try:
        # 1. Validate Role Code
        result = await db.execute(select(Role).where(Role.role_code == user_data.role_code))
        role = result.scalar_one_or_none()
        
        if not role:
            return error_response(
                message=f"Role with code '{user_data.role_code}' does not exist.",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # 2. Check if email already exists
        result = await db.execute(select(User).where(User.email == user_data.email))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            return error_response(
                message="Email already registered.",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # 3. Create User
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            name=user_data.name,
            email=user_data.email,
            mobile=user_data.mobile,
            hashed_password=hashed_password,
            role_id=role.id,
            is_active=True
        )
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        # 4. Construct Response
        user_response = UserResponse(
            id=new_user.id,
            name=new_user.name,
            email=new_user.email,
            mobile=new_user.mobile,
            role_code=role.role_code,
            is_active=new_user.is_active
        )
        
        return success_response(data=user_response.model_dump(), message="User created successfully")

    except Exception as e:
        return error_response(message=f"An error occurred during sign up: {str(e)}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
