from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    reference: str = Field(min_length=1, max_length=50)
    category: str = Field(min_length=1, max_length=50)
    unit_price: float = Field(ge=0)
    stock_quantity: int = Field(ge=0)
    min_stock: int = Field(ge=0)


class ProductOut(ProductCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SaleCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class SaleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    date: datetime
    product_id: int
    quantity: int
    unit_price: float
    total: float


class Question(BaseModel):
    question: str = Field(min_length=1)
