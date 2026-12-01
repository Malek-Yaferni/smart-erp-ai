from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Product, Sale


def create_sale(db: Session, product_id: int, quantity: int) -> Sale:
    product = db.get(Product, product_id)
    if product is None:
        raise LookupError(f"Produit {product_id} introuvable.")
    if quantity > product.stock_quantity:
        raise ValueError(
            f"Stock insuffisant pour '{product.name}' : "
            f"{product.stock_quantity} disponible(s), {quantity} demandé(s)."
        )
    sale = Sale(
        product_id=product.id,
        quantity=quantity,
        unit_price=product.unit_price,
        total=round(product.unit_price * quantity, 2),
    )
    product.stock_quantity -= quantity
    db.add(sale)
    db.commit()  # vente + baisse de stock dans la même transaction
    db.refresh(sale)
    return sale


def list_sales(db: Session) -> list[Sale]:
    return list(db.scalars(select(Sale).order_by(Sale.id.desc())))
