"""
ROUTER: /products
-----------------
HTTP-маршруты для продуктов.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.base import get_db
from app.models.user import User
from app.views.product_schemas import (
    ProductCreateRequest, ProductUpdateRequest,
    ProductResponse, ProductListResponse, ProductSearchParams,
)
from app.controllers.product_controller import ProductController
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(
    payload: ProductCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Создать продукт (требует авторизации)."""
    return ProductController.create(payload, current_user, db)


@router.get("/search", response_model=ProductListResponse)
def search_products(
    query: Optional[str] = Query(None, description="Текстовый поиск"),
    category: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    in_stock: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Поиск продуктов с фильтрами.
    Публичный эндпоинт — авторизация не нужна.
    """
    params = ProductSearchParams(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        page=page,
        page_size=page_size,
    )
    return ProductController.search(params, db)


@router.get("/my", response_model=ProductListResponse)
def my_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Мои продукты (только авторизованным)."""
    return ProductController.my_products(current_user, db)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получить продукт по ID. Публичный."""
    return ProductController.get_by_id(product_id, db)


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    payload: ProductUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Обновить продукт (только владелец)."""
    return ProductController.update(product_id, payload, current_user, db)


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Soft-delete продукта (только владелец)."""
    return ProductController.delete(product_id, current_user, db)
