from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from ..models import Product
from ..schemas import ProductCreate


def create_product(db: Session, data: ProductCreate) -> Product:
    exists = db.scalar(select(Product).where(Product.reference == data.reference))
    if exists:
        raise ValueError(f"La référence '{data.reference}' existe déjà.")
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def list_products(db: Session, search: str | None = None) -> list[Product]:
    stmt = select(Product).order_by(Product.id)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(or_(Product.name.ilike(like), Product.reference.ilike(like)))
    return list(db.scalars(stmt))


def low_stock_products(db: Session) -> list[Product]:
    # Règle : quantité en stock <= seuil minimal
    stmt = select(Product).where(Product.stock_quantity <= Product.min_stock).order_by(Product.id)
    return list(db.scalars(stmt))
