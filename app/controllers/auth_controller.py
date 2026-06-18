"""
CONTROLLER: Auth
----------------
Бизнес-логика регистрации и аутентификации.
Не знает ничего про HTTP — только про данные и правила.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.views.auth_schemas import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from app.utils.security import hash_password, verify_password, create_access_token


class AuthController:

    @staticmethod
    def register(payload: UserRegisterRequest, db: Session) -> TokenResponse:
        """Регистрация нового пользователя."""
        # Проверяем уникальность email
        if db.query(User).filter(User.email == payload.email).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email уже зарегистрирован",
            )
        # Проверяем уникальность username
        if db.query(User).filter(User.username == payload.username).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username уже занят",
            )

        user = User(
            email=payload.email,
            username=payload.username,
            hashed_password=hash_password(payload.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(data={"sub": str(user.id)})
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def login(payload: UserLoginRequest, db: Session) -> TokenResponse:
        """Логин по email + пароль."""
        user = db.query(User).filter(User.email == payload.email).first()

        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неверный email или пароль",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Аккаунт деактивирован",
            )

        token = create_access_token(data={"sub": str(user.id)})
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def get_me(current_user: User) -> UserResponse:
        """Текущий авторизованный пользователь."""
        return UserResponse.model_validate(current_user)
