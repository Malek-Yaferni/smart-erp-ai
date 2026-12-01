import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["SEED_DEMO"] = "0"

from fastapi.testclient import TestClient
from app.main import app

P = dict(name="Clavier", reference="CLV-001", category="Informatique",
         unit_price=45.0, stock_quantity=20, min_stock=5)


def test_full_flow():
    with TestClient(app) as c:
        assert c.post("/products", json=P).status_code == 201
        assert c.post("/products", json=P).status_code == 409           # référence dupliquée
        pid = c.get("/products").json()[0]["id"]

        r = c.post("/sales", json={"product_id": pid, "quantity": 5})
        assert r.status_code == 201 and r.json()["total"] == 225.0
        assert c.get("/products").json()[0]["stock_quantity"] == 15     # stock diminué

        assert c.post("/sales", json={"product_id": pid, "quantity": 999}).status_code == 400
        assert c.post("/sales", json={"product_id": 42, "quantity": 1}).status_code == 404
        assert c.get("/products").json()[0]["stock_quantity"] == 15     # inchangé après refus

        c.post("/sales", json={"product_id": pid, "quantity": 10})      # stock = 5 -> alerte
        assert len(c.get("/products/low-stock").json()) == 1
        assert len(c.get("/products", params={"search": "clv"}).json()) == 1

        a = c.post("/assistant", json={"question": "Quelle est la valeur totale du stock ?"}).json()
        assert a["data"]["valeur_stock"] == 225.0
        a = c.post("/assistant", json={"question": "Combien de ventes ont été enregistrées ?"}).json()
        assert a["data"]["nombre_ventes"] == 2
        assert "Clavier" in c.post("/assistant", json={"question": "Quels produits sont en stock faible ?"}).json()["answer"]
