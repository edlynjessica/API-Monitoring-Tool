
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_db
from src.schemas.user import UserCreate, UserResponse
from src.repositories import user_repository
from src.services.auth_service import hash_password

router = APIRouter(tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # 1. Check whether email already exists
    existing_user = user_repository.get_user_by_email(
        db, user_data.email
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # 2. Hash the password
    password_hash = hash_password(user_data.password)

    # 3. Create the user
    new_user = user_repository.create_user(
        db=db,
        name=user_data.name,
        email=user_data.email,
        password_hash=password_hash
    )

    # 4. Return user details
    return new_user
