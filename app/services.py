from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.sql import func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reviews import Review as ReviewModel
from app.models.products import Product as ProductModel
from app.db_depends import get_async_db


async def update_product_rating(
    product: ProductModel,
    session: AsyncSession = Depends(get_async_db)
) -> None:
    """
    Обновляет рэйтинг продукта.
    """
    average_grade = await session.execute(
        select(func.avg(ReviewModel.grade)).where(
            ReviewModel.product_id == product.id
        ).where(
            ReviewModel.is_active == True
        )
    )
    average_grade = average_grade.scalar() or 1.0
    product.rating = average_grade
    await session.commit()