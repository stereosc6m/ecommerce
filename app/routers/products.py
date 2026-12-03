from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update

from sqlalchemy.ext.asyncio import AsyncSession

from app.db_depends import get_async_db
from app.models.products import Product as ProductModel
from app.models.categories import Category as CategoryModel
from app.models.reviews import Review as ReviewModel
from app.schemas import (
    Product as ProductSchema,
    ProductCreate,
    Review as ReviewSchema
)
from app.models.users import User as UserModel
from app.auth import get_current_seller
from .validators import check_object


router = APIRouter(
    prefix="/products",
    tags=["products"],
)


@router.get("/", response_model=list[ProductSchema], status_code=200)
async def get_all_products(db: AsyncSession = Depends(get_async_db)):
    """
    Возвращает список всех товаров.
    """
    stmt = select(ProductModel).where(ProductModel.is_active == True)
    products = await db.scalars(stmt)
    db_products = products.all()
    return db_products


@router.post(
        "/",
        response_model=ProductSchema,
        status_code=status.HTTP_201_CREATED
    )
async def create_product(
    product: ProductCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user: UserModel = Depends(get_current_seller)
):
    """
    Создаёт новый товар, привязанный к текущему продавцу (только для 'seller').
    """
    category_result = await db.scalars(
        select(CategoryModel).where(
            CategoryModel.id == product.category_id,
            CategoryModel.is_active == True
        )
    )
    if not category_result.first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found or inactive"
        )
    db_product = ProductModel(
        **product.model_dump(), seller_id=current_user.id
    )
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


@router.put("/{product_id}", response_model=ProductSchema)
async def update_product(
    product_id: int,
    product: ProductCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user: UserModel = Depends(get_current_seller)
):
    """
    Обновляет товар, если он принадлежит текущему продавцу (только для 'seller').
    """
    result = await db.scalars(
        select(ProductModel).where(
            ProductModel.id == product_id,
            ProductModel.is_active == True
        )
    )
    db_product = result.first()
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    if db_product.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own products"
        )
    category_result = await db.scalars(
        select(CategoryModel).where(
            CategoryModel.id == product.category_id,
            CategoryModel.is_active == True
        )
    )
    if not category_result.first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found or inactive"
        )
    await db.execute(
        update(ProductModel).where(
            ProductModel.id == product_id
        ).values(**product.model_dump())
    )
    await db.commit()
    await db.refresh(db_product)
    return db_product


@router.delete("/{product_id}", response_model=ProductSchema)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user: UserModel = Depends(get_current_seller)
):
    """
    Выполняет мягкое удаление товара, если он принадлежит текущему продавцу (только для 'seller').
    """
    result = await db.scalars(
        select(ProductModel).where(
            ProductModel.id == product_id, ProductModel.is_active == True
        )
    )
    product = result.first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found or inactive"
        )
    if product.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own products"
        )
    await db.execute(
        update(ProductModel).where(ProductModel.id == product_id).values(
            is_active=False
        )
    )
    await db.commit()
    await db.refresh(product)
    return product


@router.get('/{product_id}/reviews', response_model=list[ReviewSchema])
async def get_all_reviews_of_product(
    product_id: int,
    session: AsyncSession = Depends(get_async_db)
):
    """
    Возвращает все отзывы о конкретном товаре.
    """
    product = await session.scalars(
        select(ProductModel).where(
            ProductModel.id == product_id
        ).where(
            ProductModel.is_active == True
        )
    )
    product = product.first()
    check_object(product, 'Product')
    reviews = await session.scalars(
        select(ReviewModel).where(
            ReviewModel.product_id == product_id
        ).where(ReviewModel.is_active == True)
    )
    return reviews.all()
