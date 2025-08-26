import os
import pandas as pd
import sqlalchemy as sa
import streamlit as st

st.set_page_config(page_title="Enterprise Data Platform", layout="wide")

PG_URL = os.environ.get("PG_URL") or "postgresql+psycopg2://postgres:postgres@localhost:5432/edp"
masked = PG_URL.replace("postgresql+psycopg2://postgres:postgres@", "postgresql+psycopg2://***:***@")
#st.caption(f"DB URL: {masked}")

@st.cache_resource
def get_engine(url: str):
    engine = sa.create_engine(url, pool_pre_ping=True)
    with engine.connect() as conn:
        conn.execute(sa.text("SELECT 1"))
    return engine

@st.cache_data(ttl=30)
def load_agg(_pg_url: str):
    engine = get_engine(_pg_url)
    with engine.connect() as conn:
        df = pd.read_sql(
            sa.text("""
                SELECT category, cnt, avg_price, avg_rating, ingest_ts
                FROM agg_products_by_category
                ORDER BY ingest_ts DESC
                LIMIT 1000
            """),
            conn,
        )
    return df

st.title(" Enterprise Data Platform: KPIs & Health")

try:
    df = load_agg(PG_URL)
except Exception as e:
    st.error(f"❌ DB error:\n\n```\n{e}\n```")
    st.stop()

# ===== NEW: KPI row =====
left, right = st.columns(2)
if not df.empty:
    latest_ts = df["ingest_ts"].max()
    total_rows = int(df["cnt"].sum())
    left.metric("Total Products (latest batch)", f"{total_rows:,}")
    right.metric("Latest Ingest Timestamp", str(latest_ts))
else:
    st.warning("No rows found in `agg_products_by_category`. Run Spark ETL, then refresh.")

st.subheader("Aggregations: Products by Category")
st.dataframe(df, use_container_width=True)

# ===== NEW: Simple bar chart =====
if not df.empty:
    st.subheader("Category Distribution")
    # keep only latest snapshot per category for charting
    latest_by_cat = (
        df.sort_values("ingest_ts")
          .drop_duplicates(subset=["category"], keep="last")
          .sort_values("cnt", ascending=False)
    )
    st.bar_chart(latest_by_cat.set_index("category")["cnt"])

st.divider()
#st.subheader("Runbook")
#st.markdown("""
#1. In Airflow, run **`dag_ingest_api`** then **`dag_transform_load`**.
#2. Run **Spark ETL** (Docker) to refresh `agg_products_by_category`.
#3. Refresh this page.
#""")
