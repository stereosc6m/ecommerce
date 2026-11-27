from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from app.db_depends import get_db, get_async_db
from app.models.products import Product
from app.models.categories import Category
from app.schemas import Product as ProductInfo, ProductCreate

# Создаём маршрутизатор для товаров
router = APIRouter(
    prefix="/products",
    tags=["products"],
)


@router.get("/", response_model=list[ProductInfo], status_code=200)
async def get_all_products(db: AsyncSession = Depends(get_async_db)):
    """
    Возвращает список всех товаров.
    """
    stmt = select(Product).where(Product.is_active == True)
    products = await db.scalars(stmt)
    db_products = products.all()
    return db_products


@router.post("/", response_model=ProductInfo, status_code=201)
async def create_product(
    product: ProductCreate, db: AsyncSession = Depends(get_async_db)
):
    """
    Создаёт новый товар.
    """
    stmt = select(Category).where(
        Category.id == product.category_id
    ).where(Category.is_active == True)
    category = await db.scalars(stmt)
    db_category = category.first()
    if db_category is None:
        raise HTTPException(
            status_code=400, detail='Category not found or inactive'
        )
    product = Product(**product.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product
    


@router.get("/category/{category_id}", response_model=list[ProductInfo])
async def get_products_by_category(
    category_id: int, db: AsyncSession = Depends(get_async_db)
):
    """
    Возвращает список товаров в указанной категории по её ID.
    """
    stmt = select(Category).where(Category.id == category_id)
    category = await db.scalars(stmt)
    db_category = category.first()
    if db_category is None:
        raise HTTPException(status_code=400, detail='Category not found')
    stmt = select(Product).where(Product.category_id == category_id)
    products = db.scalars(stmt)
    db_products = products.all()
    return db_products



@router.get("/{product_id}", response_model=ProductInfo, status_code=200)
async def get_product(product_id: int, db: AsyncSession = Depends(get_async_db)):
    """
    Возвращает детальную информацию о товаре по его ID.
    """
    stmt = select(Product).where(Product.id == product_id)
    product = await db.scalars(stmt)
    db_product = product.first()
    if db_product is None:
        raise HTTPException(
            status_code=404, detail='Product is not found or inactive'
        )
    return db_product


@router.put("/{product_id}", response_model=ProductInfo, status_code=200)
async def update_product(
    product_id: int,
    product_updated: ProductCreate,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Обновляет товар по его ID.
    """
    stmt = select(Product).where(Product.id == product_id)
    product = await db.scalars(stmt)
    db_product = product.first()
    if db_product is None:
        raise HTTPException(status_code=404, detail='Product not found')
    stmt = select(Category).where(
        Category.id == product_updated.category_id
    ).where(Category.is_active == True)
    category = await db.scalars(stmt)
    db_category = category.first()
    if db_category is None:
        raise HTTPException(
            status_code=400, detail='Category not found or inactive'
        )
    product_updated = product_updated.model_dump()
    for field, value in product_updated.items():
        setattr(db_product, field, value)
    db.add(db_product)
    await db.commit()
    return db_product

@router.delete("/{product_id}")
async def delete_product(
    product_id: int, db: AsyncSession = Depends(get_async_db)
) -> dict:
    """
    Удаляет товар по его ID.
    """
    stmt = select(Product).where(Product.id == product_id)
    product = await db.scalars(stmt)
    db_product = product.first()
    if db_product is None:
        raise HTTPException(status_code=404, detail='Product not found')
    db_product.is_active = False
    db.add(product)
    await db.commit()
    return {"status": "success", "message": "Product marked as inactive"}
