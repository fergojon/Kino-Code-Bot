from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Category]:
        result = await self.session.execute(select(Category).order_by(Category.name))
        return list(result.scalars().all())

    async def get(self, category_id: int) -> Category | None:
        return await self.session.get(Category, category_id)

    async def get_by_name(self, name: str) -> Category | None:
        result = await self.session.execute(select(Category).where(Category.name == name))
        return result.scalar_one_or_none()

    async def create(self, name: str) -> Category:
        category = Category(name=name)
        self.session.add(category)
        await self.session.flush()
        return category

    async def delete(self, category_id: int) -> bool:
        category = await self.get(category_id)
        if category is None:
            return False
        await self.session.delete(category)
        await self.session.flush()
        return True

    async def get_many(self, category_ids: list[int]) -> list[Category]:
        if not category_ids:
            return []
        result = await self.session.execute(select(Category).where(Category.id.in_(category_ids)))
        return list(result.scalars().all())
