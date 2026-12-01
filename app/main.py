import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from . import schemas
from .database import Base, engine, get_db, SessionLocal
from .models import Product
from .odoo.router import router as odoo_router
from .services import products as products_svc, sales as sales_svc, assistant as assistant_svc

DEMO = [
    ("Clavier", "CLV-001", "Informatique", 45.0, 20, 5),
    ("Souris", "SRS-001", "Informatique", 25.0, 3, 5),
    ("Écran 24\"", "ECR-024", "Informatique", 150.0, 8, 3),
    ("Cahier A4", "CAH-001", "Papeterie", 2.5, 100, 20),
]


def seed_demo():
    with SessionLocal() as db:
        if db.scalar(select(func.count(Product.id))) == 0:
            for n, r, c, p, s, m in DEMO:
                db.add(Product(name=n, reference=r, category=c, unit_price=p, stock_quantity=s, min_stock=m))
            db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    if os.getenv("SEED_DEMO", "1") == "1":
        seed_demo()
    yield


app = FastAPI(title="SmartERP AI", lifespan=lifespan)
app.include_router(odoo_router)


@app.get("/products", response_model=list[schemas.ProductOut])
def get_products(search: str | None = None, db: Session = Depends(get_db)):
    return products_svc.list_products(db, search)


@app.post("/products", response_model=schemas.ProductOut, status_code=201)
def add_product(data: schemas.ProductCreate, db: Session = Depends(get_db)):
    try:
        return products_svc.create_product(db, data)
    except ValueError as e:
        raise HTTPException(409, str(e))


@app.get("/products/low-stock", response_model=list[schemas.ProductOut])
def get_low_stock(db: Session = Depends(get_db)):
    return products_svc.low_stock_products(db)


@app.post("/sales", response_model=schemas.SaleOut, status_code=201)
def add_sale(data: schemas.SaleCreate, db: Session = Depends(get_db)):
    try:
        return sales_svc.create_sale(db, data.product_id, data.quantity)
    except LookupError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/sales", response_model=list[schemas.SaleOut])
def get_sales(db: Session = Depends(get_db)):
    return sales_svc.list_sales(db)


@app.post("/assistant")
def ask(q: schemas.Question, db: Session = Depends(get_db)):
    return assistant_svc.answer(db, q.question)
