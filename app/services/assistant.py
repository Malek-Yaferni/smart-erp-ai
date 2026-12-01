"""Assistant v1 : questions reconnues par mots-clés, réponses issues de la base (SQL).
Aucun chiffre n'est inventé : tout vient des requêtes."""
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..models import Product, Sale
from .products import low_stock_products


from ..assistant_text import normalize as _norm


def answer(db: Session, question: str) -> dict:
    q = _norm(question)

    if any(k in q for k in ("faible", "rupture", "low stock", "alerte")):
        items = low_stock_products(db)
        if not items:
            return {"answer": "Aucun produit en stock faible.", "data": []}
        lines = ", ".join(f"{p.name} ({p.stock_quantity}/{p.min_stock})" for p in items)
        return {
            "answer": f"{len(items)} produit(s) en stock faible : {lines}.",
            "data": [{"produit": p.name, "stock": p.stock_quantity, "seuil": p.min_stock} for p in items],
        }

    if "valeur" in q and "stock" in q:
        value = db.scalar(select(func.coalesce(func.sum(Product.unit_price * Product.stock_quantity), 0)))
        return {"answer": f"La valeur totale du stock est de {value:.2f}.", "data": {"valeur_stock": value}}

    if "vente" in q or "sales" in q:
        n = db.scalar(select(func.count(Sale.id)))
        return {"answer": f"{n} vente(s) enregistrée(s).", "data": {"nombre_ventes": n}}

    if "combien" in q and "produit" in q:
        n = db.scalar(select(func.count(Product.id)))
        in_stock = db.scalar(select(func.count(Product.id)).where(Product.stock_quantity > 0))
        return {
            "answer": f"{n} produit(s) au catalogue, dont {in_stock} disponible(s) en stock.",
            "data": {"total": n, "disponibles": in_stock},
        }

    return {
        "answer": "Je n'ai pas compris. Essayez : « Quels produits sont en stock faible ? », "
                  "« Combien de produits sont disponibles ? », « Quelle est la valeur totale du stock ? », "
                  "« Combien de ventes ont été enregistrées ? »",
        "data": None,
    }
