"""
MODEL: Product
--------------
Слой данных — структура таблицы продуктов.
В микросервисной архитектуре переедет в product-service.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database.base import Base


class Product(Base):
    __tablename__ = "products"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price       = Column(Float, nullable=False)
    category    = Column(String(100), nullable=True, index=True)
    sku         = Column(String(100), unique=True, nullable=True, index=True)
    stock       = Column(Integer, default=0)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # FK на юзера (владелец / продавец)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner    = relationship("User", back_populates="products")

    def __repr__(self) -> str:
        return f"<Product id={self.id} name={self.name} price={self.price}>"
