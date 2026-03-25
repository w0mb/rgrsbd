from __future__ import annotations

from sqlalchemy import select
from app.models.users import User
from app.repositories.base import BaseRepository
from app.repositories.mappers.mappers import UserMapper, UserWithPasswordMapper
from app.schemas.users import UserWithHashedPassword


class UsersRepository(BaseRepository):
    model = User
    mapper = UserMapper

    async def get_or_create_id_by_email(self, full_name: str, email: str) -> int:
        stmt = select(User.id).where(User.email == email).limit(1)
        result = await self.session.execute(stmt)
        row = result.first()
        if row:
            return int(row.id)

        self.session.add(User(full_name=full_name, email=email))
        await self.session.flush()
        result2 = await self.session.execute(stmt)
        created = result2.scalar_one()
        return int(created)

    async def get_user_with_hashed_password(
        self, email: str
    ) -> UserWithHashedPassword | None:
        stmt = select(User).where(User.email == email).limit(1)
        result = await self.session.execute(stmt)
        model = result.scalars().one_or_none()
        if model is None:
            return None
        return UserWithPasswordMapper.map_to_domain_entity(model)

    async def get_full_names_map(self, user_ids: list[int]) -> dict[int, str]:
        if not user_ids:
            return {}
        stmt = select(User.id, User.full_name).where(User.id.in_(user_ids))
        result = await self.session.execute(stmt)
        return {int(row.id): str(row.full_name) for row in result.all()}

