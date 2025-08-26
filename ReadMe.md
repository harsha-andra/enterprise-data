# Enterprise Data Platform
**Airflow + Spark + Postgres + Streamlit **

Enterprise data platform is a production-style, end-to-end ETl demo that shows:
- **Ingest (Airflow)** → call a products API and store raw JSON
- **Transform (Airflow)** → data quality / PII masking → curated CSV + `stg_products` (Postgres)
- **Aggregate (Spark)** → distributed group-bys → `agg_products_by_category` (Postgres)
- **Viz (Streamlit)** → KPIs, freshness, and category bar chart


---

## Architecture

```mermaid
flowchart LR
  API[(Products API)]
  API -->|Airflow: dag_ingest_api| RAW[Raw JSON (airflow_dags/raw)]
  RAW -->|Airflow: dag_transform_load| CUR[Curated CSV (airflow_dags/curated)]
  CUR -->|Spark (docker)| AGG[(Postgres: agg_products_by_category)]
  AGG --> VIEW[View: agg_products_by_category_latest]
  VIEW --> UI[Streamlit Dashboard]



After installing the requiremnts(pip install -r requirements.txt)

___How to Run:

1.Start the stack:  (docker compose up -d)

2.Create warehouse schema :

docker exec -it enterprise_data-postgres-1 psql -U postgres -d edp -f /var/lib/postgresql/data/create_star_schema.sql

3.now initilize airflow :
.docker compose up -d
.docker compose run --rm airflow-webserver airflow db init
.docker compose restart airflow-scheduler airflow-webserver
 
4.Run Etl spark:
$net = "enterprise_data_default"   # your compose network from `docker network ls`

docker run --rm -it --network $net `
  -v "${PWD}:/app" -w /app `
  -e CURATED_DIR="/app/airflow_dags/curated" `
  -e PG_JDBC_URL="jdbc:postgresql://postgres:5432/edp" `
  -e PG_USER="postgres" -e PG_PASS="postgres" `
  bitnami/spark:3.5.1 `
  /opt/bitnami/spark/bin/spark-submit `
  --packages org.postgresql:postgresql:42.7.3 `
  spark_jobs/spark_etl.py

5. To run dashboard:
$env:PG_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/edp"
streamlit run .\dashboards\streamlit_app.py



_____To verify data before opening the dahboard______

docker exec -it enterprise_data-postgres-1 psql -U postgres -d edp -c "\dt"
docker exec -it enterprise_data-postgres-1 psql -U postgres -d edp -c "SELECT COUNT(*) FROM stg_products;"
docker exec -it enterprise_data-postgres-1 psql -U postgres -d edp -c "SELECT COUNT(*) FROM agg_products_by_category;"
docker exec -it enterprise_data-postgres-1 psql -U postgres -d edp -c "SELECT * FROM agg_products_by_category ORDER BY ingest_ts DESC LIMIT 10;"
