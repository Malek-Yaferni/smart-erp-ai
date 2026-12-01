import pandas as pd
import requests
import streamlit as st

API = "http://127.0.0.1:8000"
st.set_page_config(page_title="SmartERP AI", page_icon="📦", layout="wide")

# ───────────────────────── Style ─────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
  --ink: #0F1B2D;
  --ink-2: #1B2A42;
  --bg: #F4F6FA;
  --card: #FFFFFF;
  --line: #E3E8F0;
  --text: #1C2434;
  --muted: #6B7690;
  --accent: #0EA5A4;
  --accent-soft: #DDF4F3;
  --warn: #E8A317;
  --danger: #E5484D;
  --ok: #2FA66A;
}

html, body, [class*="css"], .stApp { font-family: 'Manrope', sans-serif; }
.stApp { background: var(--bg); color: var(--text); }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }

/* Sidebar */
[data-testid="stSidebar"] { background: var(--ink); }
[data-testid="stSidebar"] * { color: #D5DCEA !important; }
[data-testid="stSidebar"] .stRadio > label { font-weight: 700; letter-spacing: .02em; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  background: var(--ink-2); border-radius: 10px; padding: .55rem .8rem;
  margin-bottom: .4rem; border: 1px solid transparent; transition: border-color .15s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { border-color: var(--accent); }

/* En-tête */
.hero {
  background: linear-gradient(120deg, var(--ink) 0%, #16465A 100%);
  border-radius: 18px; padding: 1.6rem 2rem; margin-bottom: 1.4rem;
  display: flex; align-items: center; justify-content: space-between;
}
.hero h1 { color: #fff; font-size: 1.9rem; font-weight: 800; margin: 0; letter-spacing: -.02em; }
.hero p { color: #A9BAD3; margin: .25rem 0 0; font-size: .95rem; }
.badge {
  background: rgba(255,255,255,.12); color: #fff; padding: .4rem .9rem;
  border-radius: 999px; font-size: .8rem; font-weight: 600; border: 1px solid rgba(255,255,255,.2);
}

/* KPI */
.kpi {
  background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 1.1rem 1.3rem; border-left: 5px solid var(--accent);
}
.kpi.warn { border-left-color: var(--warn); }
.kpi.danger { border-left-color: var(--danger); }
.kpi.ok { border-left-color: var(--ok); }
.kpi .label { color: var(--muted); font-size: .82rem; font-weight: 600; }
.kpi .value { font-size: 1.85rem; font-weight: 800; letter-spacing: -.02em; margin-top: .15rem; }

/* Onglets */
.stTabs [data-baseweb="tab-list"] { gap: .4rem; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] {
  height: 46px; padding: 0 1.2rem; border-radius: 10px 10px 0 0;
  font-weight: 700; color: var(--muted);
}
.stTabs [aria-selected="true"] { color: var(--accent) !important; background: var(--accent-soft); }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent); height: 3px; }

/* Titres de section */
h2, h3 { font-weight: 800 !important; letter-spacing: -.01em; }

/* Champs et boutons */
.stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"] > div {
  border-radius: 10px !important; border: 1px solid var(--line) !important; background: #fff !important;
}
.stTextInput input:focus, .stNumberInput input:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 3px var(--accent-soft) !important; }
.stButton > button, .stFormSubmitButton > button {
  background: var(--accent); color: #fff; border: 0; border-radius: 10px;
  padding: .55rem 1.3rem; font-weight: 700; transition: transform .1s, background .15s;
}
.stButton > button:hover, .stFormSubmitButton > button:hover { background: #0B8584; color: #fff; transform: translateY(-1px); }

/* Formulaires, tableaux, expanders */
[data-testid="stForm"], [data-testid="stExpander"] {
  background: var(--card); border: 1px solid var(--line) !important; border-radius: 14px;
}
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 14px; overflow: hidden; }

/* Chat */
[data-testid="stChatMessage"] {
  background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 1rem 1.2rem;
}
</style>
""",
    unsafe_allow_html=True,
)


# ───────────────────────── Helpers ─────────────────────────
def kpi(label, value, kind=""):
    return f'<div class="kpi {kind}"><div class="label">{label}</div><div class="value">{value}</div></div>'


# ───────────────────────── Sidebar ─────────────────────────
with st.sidebar:
    st.markdown("## 📦 SmartERP AI")
    source = st.radio("Source des données", ["Base locale (SQLite)", "Odoo"])
    PREFIX = "/odoo" if source == "Odoo" else ""
    st.caption("Connecté à Odoo : http://localhost:8069" if PREFIX else "Mini-ERP local")
    st.divider()
    st.caption("API : " + API)


def call(method, path, **kw):
    try:
        r = requests.request(method, API + PREFIX + path, timeout=30, **kw)
    except requests.ConnectionError:
        st.error("API injoignable. Lancez : uvicorn app.main:app --reload")
        st.stop()
    if r.status_code == 502:
        st.error(r.json().get("detail", "Erreur Odoo"))
        st.stop()
    return r


# ───────────────────────── Données ─────────────────────────
prods = call("GET", "/products").json()
sales = call("GET", "/sales").json()
low = call("GET", "/products/low-stock").json()

df_prod = pd.DataFrame(prods)
df_sales = pd.DataFrame(sales)

nb_prod = len(df_prod)
nb_low = len(low)
nb_out = int((df_prod["stock_quantity"] <= 0).sum()) if nb_prod else 0
ca = float(df_sales["total"].sum()) if not df_sales.empty and "total" in df_sales else 0.0

# ───────────────────────── En-tête ─────────────────────────
st.markdown(
    f"""
<div class="hero">
  <div>
    <h1>SmartERP AI</h1>
    <p>Stocks, ventes et alertes, avec un assistant qui répond à partir de vos données.</p>
  </div>
  <span class="badge">{'● Odoo' if PREFIX else '● Base locale'}</span>
</div>
""",
    unsafe_allow_html=True,
)

c1, c2, c3, c4 = st.columns(4)
c1.markdown(kpi("Produits", nb_prod), unsafe_allow_html=True)
c2.markdown(kpi("Chiffre d'affaires", f"{ca:,.2f}".replace(",", " ")), unsafe_allow_html=True)
c3.markdown(kpi("Stock faible", nb_low, "warn" if nb_low else "ok"), unsafe_allow_html=True)
c4.markdown(kpi("Ruptures", nb_out, "danger" if nb_out else "ok"), unsafe_allow_html=True)
st.write("")

tab_prod, tab_sales, tab_alert, tab_ai = st.tabs(["📋 Produits", "🛒 Ventes", "🚨 Alertes", "🤖 Assistant"])

# ───────────────────────── Produits ─────────────────────────
with tab_prod:
    search = st.text_input("Rechercher", placeholder="Nom ou référence", label_visibility="collapsed")
    shown = call("GET", "/products", params={"search": search or None}).json()
    df = pd.DataFrame(shown)
    if df.empty:
        st.info("Aucun produit ne correspond à cette recherche.")
    else:
        def statut(row):
            if row["stock_quantity"] <= 0:
                return "🔴 Rupture"
            if row["stock_quantity"] <= row["min_stock"]:
                return "🟠 Faible"
            return "🟢 OK"

        df["statut"] = df.apply(statut, axis=1)
        smax = max(int(df["stock_quantity"].max()), 1)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "name": "Nom",
                "reference": "Référence",
                "category": "Catégorie",
                "unit_price": st.column_config.NumberColumn("Prix unitaire", format="%.2f"),
                "stock_quantity": st.column_config.ProgressColumn(
                    "Stock", min_value=0, max_value=smax, format="%d"
                ),
                "min_stock": st.column_config.NumberColumn("Seuil", width="small"),
                "statut": "Statut",
            },
        )

    with st.expander("➕ Ajouter un produit"):
        with st.form("add_product", clear_on_submit=True, border=False):
            a, b, c = st.columns(3)
            name = a.text_input("Nom")
            ref = b.text_input("Référence")
            cat = c.text_input("Catégorie")
            price = a.number_input("Prix unitaire", min_value=0.0, step=0.5)
            stock = b.number_input("Stock", min_value=0, step=1)
            mini = c.number_input("Seuil minimal", min_value=0, step=1)
            if st.form_submit_button("Ajouter le produit"):
                r = call(
                    "POST",
                    "/products",
                    json=dict(name=name, reference=ref, category=cat, unit_price=price,
                              stock_quantity=int(stock), min_stock=int(mini)),
                )
                if r.status_code == 201:
                    st.toast("Produit ajouté", icon="✅")
                    st.rerun()
                else:
                    st.error(r.json().get("detail", r.text))

# ───────────────────────── Ventes ─────────────────────────
with tab_sales:
    left, right = st.columns([1, 1.6], gap="large")

    with left:
        st.subheader("Nouvelle vente")
        if prods:
            options = {
                f"{p['name']} ({p['reference']}) — stock : {p['stock_quantity']}": p["id"] for p in prods
            }
            with st.form("sale"):
                choice = st.selectbox("Produit", list(options))
                qty = st.number_input("Quantité", min_value=1, step=1)
                if st.form_submit_button("Enregistrer la vente", use_container_width=True):
                    r = call("POST", "/sales", json={"product_id": options[choice], "quantity": int(qty)})
                    if r.status_code == 201:
                        s = r.json()
                        st.success(f"Vente n°{s['id']} enregistrée. Total : {s['total']:.2f}")
                    else:
                        st.error(r.json().get("detail", r.text))
        else:
            st.info("Ajoutez d'abord un produit pour enregistrer une vente.")

    with right:
        st.subheader("Historique")
        if df_sales.empty:
            st.info("Aucune vente enregistrée pour le moment.")
        else:
            st.dataframe(
                df_sales,
                use_container_width=True,
                hide_index=True,
                column_config={"total": st.column_config.NumberColumn("Total", format="%.2f")},
            )
            if "total" in df_sales and "product_id" in df_sales:
                st.caption("Chiffre d'affaires par produit")
                names = {p["id"]: p["name"] for p in prods}
                chart = (
                    df_sales.assign(produit=df_sales["product_id"].map(names).fillna(df_sales["product_id"].astype(str)))
                    .groupby("produit")["total"].sum()
                )
                st.bar_chart(chart, color="#0EA5A4", height=240)

# ───────────────────────── Alertes ─────────────────────────
with tab_alert:
    if low:
        st.warning(f"{len(low)} produit(s) sous le seuil minimal. Pensez à réapprovisionner.")
        st.dataframe(
            pd.DataFrame(low),
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": "Nom",
                "reference": "Référence",
                "category": "Catégorie",
                "unit_price": st.column_config.NumberColumn("Prix unitaire", format="%.2f"),
                "stock_quantity": "Stock",
                "min_stock": "Seuil",
            },
        )
    else:
        st.success("Tous les stocks sont au-dessus de leur seuil.")

# ───────────────────────── Assistant ─────────────────────────
with tab_ai:
    if "chat" not in st.session_state:
        st.session_state.chat = []

    def ask(question):
        st.session_state.chat.append({"role": "user", "content": question})
        res = call("POST", "/assistant", json={"question": question}).json()
        st.session_state.chat.append(
            {"role": "assistant", "content": res["answer"], "data": res.get("data")}
        )

    if not st.session_state.chat:
        st.caption("Essayez une de ces questions :")
        s1, s2, s3 = st.columns(3)
        suggestions = [
            "Quels produits sont en stock faible ?",
            "Quel est le chiffre d'affaires total ?",
            "Quel produit se vend le mieux ?",
        ]
        for col, text in zip((s1, s2, s3), suggestions):
            if col.button(text, use_container_width=True):
                ask(text)
                st.rerun()

    for m in st.session_state.chat:
        with st.chat_message(m["role"], avatar="🧑‍💼" if m["role"] == "user" else "🤖"):
            st.write(m["content"])
            if m.get("data"):
                with st.expander("Données brutes (depuis la base)"):
                    st.json(m["data"])

    if q := st.chat_input("Posez une question sur vos stocks ou vos ventes"):
        ask(q)
        st.rerun()

    if st.session_state.chat and st.button("Effacer la conversation"):
        st.session_state.chat = []
        st.rerun()