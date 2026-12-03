from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.sql import func
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.db_depends import get_async_db
from app.schemas import Review as ReviewSchema, ReviewCreate
from app.models.reviews import Review as ReviewModel
from app.models.products import Product as ProductModel
from app.models.users import User
from app.services import update_product_rating
from .validators import (
    check_object,
    check_review_grade,
    buyer_check,
    check_author_or_admin
)

router = APIRouter(prefix='/reviews', tags=['reviews'])



@router.post(
    '/', response_model=ReviewSchema, status_code=status.HTTP_201_CREATED
)
async def create_review(
    review: ReviewCreate,
    session: AsyncSession = Depends(get_async_db),
    user: User = Depends(get_current_user)
):
    """
    Создаёт отзыв о продукте.
    """
    buyer_check(user.role)
    product = await session.scalars(
        select(ProductModel).where(
            ProductModel.id == review.product_id
        ).where(ProductModel.is_active == True)
    )
    product = product.first()
    check_object(product, 'Product')
    check_review_grade(review.grade)
    review_db = ReviewModel(**review.model_dump())
    review_db.user_id = user.id
    session.add(review_db)
    await session.commit()
    await update_product_rating(product, session)
    await session.refresh(review_db)
    return review_db


@router.get('/', response_model=list[ReviewSchema])
async def get_reviews(
    session: AsyncSession = Depends(get_async_db)
):
    """
    Возвращает все отзывы.
    """
    reviews = await session.scalars(
        select(ReviewModel).where(
            ReviewModel.is_active == True
        )
    )
    reviews = reviews.all()
    return reviews


@router.delete('/review_id')
async def delete_review(
    review_id: int,
    session: AsyncSession = Depends(get_async_db),
    user: User = Depends(get_current_user)
) -> dict:
    """
    Удаляет (деактивирует) отзыв.
    """
    review = await session.scalars(
        select(ReviewModel).where(
            ReviewModel.id == review_id
        ).where(
            ReviewModel.is_active == True
        )
    )
    review = review.first()
    product = await session.scalars(
        select(ProductModel).where(
            ProductModel.id == review.product_id
        ).where(
            ProductModel.is_active == True
        )
    )
    product = product.first()
    check_object(review, 'Review')
    check_author_or_admin(user, review.user_id)
    review.is_active = False
    await session.commit()
    await update_product_rating(product, session)
    return {"message": "Review deleted"}
