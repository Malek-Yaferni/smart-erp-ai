from fastapi import APIRouter, HTTPException
from .. import schemas
from . import service as svc
from .client import OdooError

router = APIRouter(prefix="/odoo", tags=["odoo"])


def _guard(fn, *a):
    try:
        return fn(*a)
    except OdooError as e:
        raise HTTPException(502, str(e))
    except LookupError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/products")
def products(search: str | None = None):
    return _guard(svc.list_products, search)


@router.get("/products/low-stock")
def low_stock():
    return _guard(svc.low_stock_products)


@router.post("/products", status_code=201)
def add_product(data: schemas.ProductCreate):
    return _guard(svc.create_product, data.model_dump())


@router.post("/sales", status_code=201)
def add_sale(data: schemas.SaleCreate):
    return _guard(svc.create_sale, data.product_id, data.quantity)


@router.get("/sales")
def sales():
    return _guard(svc.list_sales)


@router.post("/assistant")
def ask(q: schemas.Question):
    return _guard(svc.answer, q.question)
