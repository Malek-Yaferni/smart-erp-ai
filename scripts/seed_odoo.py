"""Insère les produits de démonstration dans Odoo (via l'API). Usage : python -m scripts.seed_odoo"""
from app.odoo import service
from app.main import DEMO

for name, ref, cat, price, stock, mini in DEMO:
    try:
        service.create_product(dict(name=name, reference=ref, category=cat, unit_price=price,
                                    stock_quantity=stock, min_stock=mini))
        print("créé :", name)
    except ValueError as e:
        print("ignoré :", e)
