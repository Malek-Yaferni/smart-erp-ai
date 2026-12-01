# SmartERP AI

Prototype de gestion d'entreprise inspiré des ERP : produits, ventes, stocks, alertes
et un assistant qui répond à des questions à partir des données de la base.

## Architecture
- **FastAPI** : API (`app/main.py`)
- **SQLite + SQLAlchemy** : données (`app/database.py`, `app/models.py`)
- **Services** : logique métier (`app/services/`)
- **Streamlit** : interface (`app/ui.py`)

## Lancer
```bash
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload          # terminal 1  -> http://127.0.0.1:8000/docs
streamlit run app/ui.py                # terminal 2
pytest                                 # tests
```
Quatre produits de démonstration sont créés au premier démarrage.

## Intégration Odoo (optionnelle)
Odoo 17 tourne en local via Docker ; le projet lit et écrit dans Odoo par son API XML-RPC.
Le sélecteur « Source des données » de l'interface bascule entre la base locale et Odoo.

```bash
docker compose up -d db
# initialisation unique (installe Ventes + Stock, crée la base « smarterp », quelques minutes)
docker compose run --rm odoo odoo -d smarterp -i sale_management,stock --without-demo=all --stop-after-init
docker compose up -d odoo          # http://localhost:8069  (identifiants : admin / admin)
python -m scripts.seed_odoo        # produits de démonstration dans Odoo
```
Les routes Odoo sont sous `/odoo/...` (voir `/docs`). Configuration : variables `ODOO_URL`, `ODOO_DB`,
`ODOO_USER`, `ODOO_PASSWORD` (voir `.env.example`). Les fichiers sont dans `app/odoo/`.

## Fonctionnalités réalisées
- Ajout, liste et recherche de produits (nom ou référence)
- Enregistrement d'une vente avec vérification du stock et mise à jour atomique
- Refus de toute vente supérieure au stock disponible
- Alertes : stock <= seuil minimal
- Assistant (sans LLM) : stock faible, nombre de produits, valeur du stock, nombre de ventes — réponses issues de requêtes SQL

## Limites
- L'intégration Odoo n'a pas été testée contre une instance réelle par l'auteur du code : à valider chez vous
- Pas d'authentification, de fournisseurs, d'achats, ni d'historique des mouvements de stock
- Assistant à mots-clés (pas de LLM ni de tool calling)
- SQLite, pas de migrations

## Suite
Fournisseurs/achats, PostgreSQL, Odoo, assistant LLM avec tool calling, prévision de la demande.
