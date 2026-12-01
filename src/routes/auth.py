
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.dependencies import get_db
from src.schemas.user import UserCreate, UserResponse
from src.repositories import user_repository
from src.services.auth_service import hash_password

from src.schemas.user import UserLogin
from src.schemas.token import Token
from src.services.auth_service import verify_password
from src.services.token_service import create_access_token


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


@router.post("/login", response_model=Token)
def login_user(
    credentials: UserLogin,
    db: Session = Depends(get_db)
):
    user = user_repository.get_user_by_email(
        db, credentials.email
    )

    if not user or not verify_password(
        credentials.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        {"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


from src.dependencies import get_current_user

@router.get("/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return current_user
