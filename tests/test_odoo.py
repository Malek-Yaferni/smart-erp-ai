import os, tempfile
os.environ.setdefault("DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/t.db")
os.environ.setdefault("SEED_DEMO", "0")

from fastapi.testclient import TestClient
from app.main import app
from app.odoo import service
from app.odoo.client import OdooError


def test_odoo_routes_with_fake_service(monkeypatch):
    fake = [{"id": 1, "name": "Souris", "reference": "SRS-001", "category": "Info",
             "unit_price": 25.0, "stock_quantity": 3, "min_stock": 5}]
    monkeypatch.setattr(service, "list_products", lambda s=None: fake)
    monkeypatch.setattr(service, "low_stock_products", lambda: fake)

    def refuse(pid, qty):
        raise ValueError("Stock insuffisant")
    monkeypatch.setattr(service, "create_sale", refuse)

    with TestClient(app) as c:
        assert c.get("/odoo/products").json()[0]["name"] == "Souris"
        assert len(c.get("/odoo/products/low-stock").json()) == 1
        assert c.post("/odoo/sales", json={"product_id": 1, "quantity": 9}).status_code == 400

        def down(*a):
            raise OdooError("Odoo injoignable")
        monkeypatch.setattr(service, "list_products", down)
        assert c.get("/odoo/products").status_code == 502
