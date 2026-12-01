"""Client pour l'API externe JSON-2 d'Odoo 19/20 (remplace XML-RPC).
Authentification : clé API (en-tête Authorization: bearer ...)."""
import os
import requests


class OdooError(Exception):
    pass


class OdooClient:
    def call(self, model: str, method: str, **params):
        url = os.getenv("ODOO_URL", "http://localhost:8069").rstrip("/")
        db = os.getenv("ODOO_DB", "smarterp")
        api_key = os.getenv("ODOO_API_KEY", "")
        if not api_key:
            raise OdooError("Variable ODOO_API_KEY non définie (voir README).")
        try:
            r = requests.post(
                f"{url}/json/2/{model}/{method}",
                json=params,
                headers={"Authorization": f"bearer {api_key}", "X-Odoo-Database": db},
                timeout=30,
            )
        except requests.RequestException as e:
            raise OdooError(f"Odoo injoignable ({url}) : {e}")
        if r.status_code == 401:
            raise OdooError("Clé API refusée (vérifiez ODOO_API_KEY et ODOO_DB).")
        if not r.ok:
            try:
                msg = r.json().get("message") or r.text[:300]
            except ValueError:
                msg = r.text[:300]
            raise OdooError(f"Erreur Odoo {r.status_code} sur {model}.{method} : {msg}")
        return r.json()


client = OdooClient()
