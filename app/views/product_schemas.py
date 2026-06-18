"""
VIEWS (Schemas): Products
-------------------------
Схемы для продуктов — валидация + сериализация.
"""
from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional, List


# ── Создание / обновление ─────────────────────────────────────────────────────

class ProductCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    sku: Optional[str] = None
    stock: int = 0

    @field_validator("price")
    @classmethod
    def price_positive(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Цена не может быть отрицательной")
        return round(v, 2)

    @field_validator("stock")
    @classmethod
    def stock_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Количество не может быть отрицательным")
        return v


class ProductUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    sku: Optional[str] = None
    stock: Optional[int] = None
    is_active: Optional[bool] = None


# ── Ответы ────────────────────────────────────────────────────────────────────

class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    category: Optional[str]
    sku: Optional[str]
    stock: int
    is_active: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int


# ── Фильтры для поиска ────────────────────────────────────────────────────────

class ProductSearchParams(BaseModel):
    query: Optional[str] = None          # поиск по name/description
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    in_stock: Optional[bool] = None
    page: int = 1
    page_size: int = 20

    @field_validator("page")
    @classmethod
    def page_positive(cls, v: int) -> int:
        return max(1, v)

    @field_validator("page_size")
    @classmethod
    def page_size_limit(cls, v: int) -> int:
        return min(max(1, v), 100)
