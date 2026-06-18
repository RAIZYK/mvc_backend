"""
CONTROLLER: Products
--------------------
Бизнес-логика CRUD + поиск продуктов.
"""
import math
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from fastapi import HTTPException, status

from app.models.product import Product
from app.models.user import User
from app.views.product_schemas import (
    ProductCreateRequest, ProductUpdateRequest,
    ProductResponse, ProductListResponse, ProductSearchParams,
)


class ProductController:

    @staticmethod
    def create(payload: ProductCreateRequest, owner: User, db: Session) -> ProductResponse:
        """Создать продукт."""
        if payload.sku:
            exists = db.query(Product).filter(Product.sku == payload.sku).first()
            if exists:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Продукт с SKU '{payload.sku}' уже существует",
                )

        product = Product(**payload.model_dump(), owner_id=owner.id)
        db.add(product)
        db.commit()
        db.refresh(product)
        return ProductResponse.model_validate(product)

    @staticmethod
    def get_by_id(product_id: int, db: Session) -> ProductResponse:
        """Получить продукт по ID."""
        product = db.query(Product).filter(
            Product.id == product_id,
            Product.is_active == True,
        ).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Продукт не найден",
            )
        return ProductResponse.model_validate(product)

    @staticmethod
    def search(params: ProductSearchParams, db: Session) -> ProductListResponse:
        """
        Поиск продуктов с фильтрами:
        - текстовый поиск по name + description
        - фильтр по категории
        - диапазон цены
        - наличие на складе
        - пагинация
        """
        query = db.query(Product).filter(Product.is_active == True)

        # Текстовый поиск
        if params.query:
            term = f"%{params.query.lower()}%"
            query = query.filter(
                or_(
                    Product.name.ilike(term),
                    Product.description.ilike(term),
                )
            )

        # Категория
        if params.category:
            query = query.filter(Product.category.ilike(f"%{params.category}%"))

        # Диапазон цены
        if params.min_price is not None:
            query = query.filter(Product.price >= params.min_price)
        if params.max_price is not None:
            query = query.filter(Product.price <= params.max_price)

        # Наличие
        if params.in_stock is True:
            query = query.filter(Product.stock > 0)
        elif params.in_stock is False:
            query = query.filter(Product.stock == 0)

        total = query.count()
        pages = math.ceil(total / params.page_size) if total > 0 else 1
        offset = (params.page - 1) * params.page_size

        items = query.offset(offset).limit(params.page_size).all()

        return ProductListResponse(
            items=[ProductResponse.model_validate(p) for p in items],
            total=total,
            page=params.page,
            page_size=params.page_size,
            pages=pages,
        )

    @staticmethod
    def update(product_id: int, payload: ProductUpdateRequest, owner: User, db: Session) -> ProductResponse:
        """Обновить продукт (только владелец)."""
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Продукт не найден")
        if product.owner_id != owner.id:
            raise HTTPException(status_code=403, detail="Нет прав на редактирование")

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)

        db.commit()
        db.refresh(product)
        return ProductResponse.model_validate(product)

    @staticmethod
    def delete(product_id: int, owner: User, db: Session) -> dict:
        """Soft-delete продукта (только владелец)."""
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Продукт не найден")
        if product.owner_id != owner.id:
            raise HTTPException(status_code=403, detail="Нет прав на удаление")

        product.is_active = False
        db.commit()
        return {"message": f"Продукт {product_id} деактивирован", "success": True}

    @staticmethod
    def my_products(owner: User, db: Session) -> ProductListResponse:
        """Все продукты текущего пользователя."""
        items = db.query(Product).filter(Product.owner_id == owner.id).all()
        return ProductListResponse(
            items=[ProductResponse.model_validate(p) for p in items],
            total=len(items),
            page=1,
            page_size=len(items),
            pages=1,
        )
