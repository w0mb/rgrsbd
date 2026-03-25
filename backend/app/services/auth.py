from datetime import datetime, timezone, timedelta

from fastapi import HTTPException
from passlib.context import CryptContext
import jwt

from app.config import settings
from app.schemas.users import UserRequestAddDTO, UserAddDTO
from app.services.base import BaseService


class AuthService(BaseService):
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode |= {"exp": expire}
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password, hashed_password):
        return self.pwd_context.verify(plain_password, hashed_password)

    def decode_token(self, token: str) -> dict:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])

    async def register_user(self, data: UserRequestAddDTO):
        hashed_password = self.hash_password(data.password)
        new_user_data = UserAddDTO(email=data.email, hashed_password=hashed_password, full_name=data.full_name, role="regular")
        await self.db.users.add(new_user_data)
        await self.db.commit()

    async def login_user(self, data: UserRequestAddDTO) -> str:
        user = await self.db.users.get_user_with_hashed_password(email=data.email)
        if not user:
            raise HTTPException(status_code=404, detail="такой email не зарегестрирован")
        if not self.verify_password(data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="неверный пароль")
        access_token = self.create_access_token({"user_id": user.id})
        return access_token

    async def get_one_or_none_user(self, user_id: int):
        return await self.db.users.get_one_or_none(id=user_id)
