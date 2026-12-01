"""Mêmes opérations que app/services/, mais les données vivent dans Odoo."""
from .client import client
from ..assistant_text import normalize

PRODUCT_FIELDS = ["name", "default_code", "categ_id", "list_price", "qty_available"]
LINE_FIELDS = ["order_id", "create_date", "product_id", "product_uom_qty", "price_unit", "price_subtotal"]


def _id(v):
    """Un champ many2one peut arriver sous la forme [id, nom] ou id."""
    return v[0] if isinstance(v, (list, tuple)) else v


def _name(v):
    return v[1] if isinstance(v, (list, tuple)) and len(v) > 1 else ""


def _create(model, vals):
    res = client.call(model, "create", vals_list=[vals])
    return res[0] if isinstance(res, list) else res


def _min_stocks(product_ids):
    if not product_ids:
        return {}
    rules = client.call("stock.warehouse.orderpoint", "search_read",
                        domain=[("product_id", "in", product_ids)], fields=["product_id", "product_min_qty"])
    return {_id(r["product_id"]): int(r["product_min_qty"]) for r in rules}


def _format(records):
    mins = _min_stocks([r["id"] for r in records])
    return [{
        "id": r["id"],
        "name": r["name"],
        "reference": r["default_code"] or "",
        "category": _name(r["categ_id"]) if r["categ_id"] else "",
        "unit_price": r["list_price"],
        "stock_quantity": int(r["qty_available"]),
        "min_stock": mins.get(r["id"], 0),
    } for r in records]


def list_products(search=None):
    domain = [("is_storable", "=", True)]
    if search:
        domain += ["|", ("name", "ilike", search), ("default_code", "ilike", search)]
    recs = client.call("product.product", "search_read", domain=domain, fields=PRODUCT_FIELDS, order="id")
    return _format(recs)


def low_stock_products():
    return [p for p in list_products() if p["stock_quantity"] <= p["min_stock"]]


def _category_id(name):
    found = client.call("product.category", "search", domain=[("name", "=", name)], limit=1)
    return found[0] if found else _create("product.category", {"name": name})


def _internal_location():
    wh = client.call("stock.warehouse", "search_read", domain=[], fields=["lot_stock_id"], limit=1)
    return _id(wh[0]["lot_stock_id"]), wh[0]["id"]


def create_product(data: dict):
    if client.call("product.product", "search_count", domain=[("default_code", "=", data["reference"])]):
        raise ValueError(f"La référence '{data['reference']}' existe déjà.")
    pid = _create("product.product", {
        "name": data["name"], "default_code": data["reference"], "list_price": data["unit_price"],
        "type": "consu", "is_storable": True, "categ_id": _category_id(data["category"]),
    })
    location_id, warehouse_id = _internal_location()
    if data["stock_quantity"] > 0:
        quant = _create("stock.quant", {
            "product_id": pid, "location_id": location_id, "inventory_quantity": data["stock_quantity"]})
        client.call("stock.quant", "action_apply_inventory", ids=[quant])
    _create("stock.warehouse.orderpoint", {
        "product_id": pid, "warehouse_id": warehouse_id, "location_id": location_id,
        "product_min_qty": data["min_stock"], "product_max_qty": data["min_stock"] * 2 + 1})
    rec = client.call("product.product", "read", ids=[pid], fields=PRODUCT_FIELDS)
    return _format(rec)[0]


def _format_line(line):
    return {"id": _id(line["order_id"]), "date": line["create_date"], "product_id": _id(line["product_id"]),
            "quantity": int(line["product_uom_qty"]), "unit_price": line["price_unit"],
            "total": line["price_subtotal"]}


def _customer():
    found = client.call("res.partner", "search", domain=[("name", "=", "Client comptoir")], limit=1)
    return found[0] if found else _create("res.partner", {"name": "Client comptoir"})


def create_sale(product_id: int, quantity: int):
    recs = client.call("product.product", "read", ids=[product_id], fields=PRODUCT_FIELDS)
    if not recs:
        raise LookupError(f"Produit {product_id} introuvable.")
    p = recs[0]
    if quantity > int(p["qty_available"]):
        raise ValueError(f"Stock insuffisant pour '{p['name']}' : "
                         f"{int(p['qty_available'])} disponible(s), {quantity} demandé(s).")
    order = _create("sale.order", {
        "partner_id": _customer(),
        "order_line": [[0, 0, {"product_id": product_id, "product_uom_qty": quantity}]]})
    client.call("sale.order", "action_confirm", ids=[order])
    # La livraison validée fait baisser le stock dans Odoo.
    pickings = client.call("sale.order", "read", ids=[order], fields=["picking_ids"])[0]["picking_ids"]
    if pickings:
        client.call("stock.picking", "action_assign", ids=pickings)
        client.call("stock.picking", "button_validate", ids=pickings,
                    context={"skip_immediate": True, "skip_backorder": True})
    line = client.call("sale.order.line", "search_read", domain=[("order_id", "=", order)],
                       fields=LINE_FIELDS, limit=1)[0]
    return _format_line(line)


def list_sales():
    lines = client.call("sale.order.line", "search_read",
                        domain=[("state", "in", ["sale", "done"])], fields=LINE_FIELDS, order="id desc")
    return [_format_line(l) for l in lines]


def answer(question: str) -> dict:
    q = normalize(question)
    products = list_products()
    if any(k in q for k in ("chiffre", "affaires", "revenu", "recette")):
        ca = sum(sale["total"] for sale in list_sales())
        return {"answer": f"Chiffre d'affaires total (Odoo) : {ca:.2f}.",
                "data": {"chiffre_affaires": ca}}
    if any(k in q for k in ("faible", "rupture", "low stock", "alerte")):
        low = [p for p in products if p["stock_quantity"] <= p["min_stock"]]
        if not low:
            return {"answer": "Aucun produit en stock faible (données Odoo).", "data": []}
        txt = ", ".join(f"{p['name']} ({p['stock_quantity']}/{p['min_stock']})" for p in low)
        return {"answer": f"{len(low)} produit(s) en stock faible dans Odoo : {txt}.", "data": low}
    if "valeur" in q and "stock" in q:
        v = sum(p["unit_price"] * p["stock_quantity"] for p in products)
        return {"answer": f"Valeur totale du stock (Odoo) : {v:.2f}.", "data": {"valeur_stock": v}}
    if "vente" in q or "sales" in q:
        n = client.call("sale.order", "search_count", domain=[("state", "in", ["sale", "done"])])
        return {"answer": f"{n} vente(s) confirmée(s) dans Odoo.", "data": {"nombre_ventes": n}}
    if "combien" in q and "produit" in q:
        avail = sum(1 for p in products if p["stock_quantity"] > 0)
        return {"answer": f"{len(products)} produit(s) dans Odoo, dont {avail} disponible(s).",
                "data": {"total": len(products), "disponibles": avail}}
    return {"answer": "Je n'ai pas compris. Essayez : stock faible, nombre de produits, "
                      "valeur du stock, nombre de ventes.", "data": None}
