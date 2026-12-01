# SmartERP AI

Prototype de gestion d'entreprise inspiré des ERP : **produits, ventes, stocks, alertes**
et un **assistant** qui répond aux questions à partir des données réelles de la base
(il n'invente aucun chiffre).

## Aperçu

### Ajout d'un produit
![Ajout d'un produit](docs/images/ajout-produit.png)

### Enregistrement d'une vente (le stock diminue automatiquement)
![Enregistrement d'une vente](docs/images/vente.png)

### Assistant : réponses issues de la base de données
![Assistant](docs/images/assistant.png)


## Architecture

| Couche | Technologie | Fichiers |
|---|---|---|
| API | FastAPI | `app/main.py` |
| Données | SQLite + SQLAlchemy | `app/database.py`, `app/models.py` |
| Validation | Pydantic | `app/schemas.py` |
| Logique métier | Python | `app/services/` |
| Interface | Streamlit | `app/ui.py` |
| Intégration ERP | Odoo (API JSON-2) | `app/odoo/` |

Chaque couche ne parle qu'à la suivante : interface -> API -> services -> données.

## Lancer le projet

```powershell
python -m venv .venv
.venv\Scripts\activate                 # Linux/Mac : source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload          # terminal 1 -> http://127.0.0.1:8000/docs
streamlit run app/ui.py                # terminal 2
pytest                                 # tests
```

Quatre produits de démonstration sont créés au premier démarrage.
Lancez les commandes depuis la racine du projet.

## Fonctionnalités réalisées

- Ajout, liste et recherche de produits (par nom ou référence)
- Enregistrement d'une vente avec vérification du stock et mise à jour atomique
- Refus de toute vente supérieure au stock disponible
- Historique des ventes
- Alertes de stock faible (stock <= seuil minimal)
- Assistant (sans LLM) : stock faible, nombre de produits, valeur du stock,
  nombre de ventes, chiffre d'affaires, avec des réponses issues de requêtes SQL
- Tests automatiques (pytest)

## Intégration Odoo (en cours)

Le projet peut lire et écrire dans une instance Odoo 19/20 via l'API externe **JSON-2**
(authentification par clé API). Le sélecteur « Source des données » de l'interface
bascule entre la base locale et Odoo.

1. Dans Odoo : installer les applications **Ventes** et **Inventaire**.
2. Créer une clé API : avatar > Préférences > Sécurité du compte > Nouvelle clé API.
3. Définir les variables (PowerShell), puis insérer les produits de démonstration :

```powershell
$env:ODOO_URL="http://localhost:8069"
$env:ODOO_DB="smarterp"
$env:ODOO_API_KEY="votre-cle"
python -m scripts.seed_odoo
```

Les routes Odoo sont sous `/odoo/...` (voir `/docs`). Code dans `app/odoo/`.
Ne publiez jamais votre clé API.

## Limites

- L'intégration Odoo n'a pas encore été validée de bout en bout contre une instance réelle
- Pas d'authentification, de fournisseurs, d'achats, ni d'historique des mouvements de stock
- Assistant à mots-clés (pas de LLM ni de tool calling)
- SQLite, pas de migrations

## Suite

Historique des mouvements de stock, fournisseurs/achats, PostgreSQL et rôles utilisateurs,
assistant LLM avec tool calling, prévision de la demande.