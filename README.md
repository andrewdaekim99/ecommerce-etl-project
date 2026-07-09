# E-Commerce ETL Pipeline

A production-style ETL pipeline that ingests raw e-commerce order data, cleans and validates it in Python, loads it into PostgreSQL, and exposes a SQL reporting layer for business insights. The whole thing is orchestrated by Airflow and containerized with Docker.

## Why I Built This

I spent 4 years at Lexim Global building data integrations between e-commerce platforms (Salesforce, Magento) and backend ERP systems (NetSuite) using MuleSoft. That work taught me how ETL pipelines actually behave in production — foreign key sequencing, idempotency, data quality edge cases, orchestration.

This project rebuilds those same concepts from scratch in Python and SQL. MuleSoft's GUI abstracts away a lot of what's really happening under the hood — I wanted a portfolio piece where every line of code is something I wrote and can explain.

## Architecture

```
CSV Files (Brazilian E-Commerce Dataset — Kaggle)
        |
        v  [extract.py]
  Raw Python Dicts
        |
        v  [transform.py + transform_helpers.py]
  Clean, Validated Dicts
        |
        v  [load.py]
  PostgreSQL Database (7 tables, foreign keys, indexes)
        |
        v  [reports.sql]
  Business Insights
        |
  [Airflow DAG — orchestrates the full pipeline on a daily schedule]
```

## Tech Stack

- **Python 3.11** — Standard language for data engineering work. All extract and transform logic is written in plain Python with no pandas, so the data flow is explicit and easy to reason about.
- **PostgreSQL 15** — Open-source relational database used across most modern data stacks. Running locally via Docker mirrors how teams work in real environments.
- **psycopg2** — Standard PostgreSQL adapter for Python. Raw SQL is used throughout rather than an ORM to keep the queries transparent.
- **Apache Airflow 2.8** — Industry-standard pipeline orchestrator. Handles scheduling, task dependencies, retries, and gives visibility into runs through the web UI.
- **Docker Compose** — Runs PostgreSQL and Airflow together in a single command with proper networking between services.
- **Brazilian E-Commerce Dataset (Kaggle)** — Real-world data with 100k+ orders across 7 related tables. Comes with the kind of nulls, encoding issues, and typos you actually hit in production.

## Project Structure

```
ecommerce-etl/
├── dags/
│   └── ecommerce_etl_dag.py
├── data/
│   └── raw/                        # gitignored — pulled from Kaggle
├── sql/
│   ├── create_schema.sql
│   └── reports.sql
├── src/
│   ├── db.py                       # DB connection helper
│   ├── extract.py
│   ├── transform_helpers.py
│   ├── transform.py
│   ├── load.py
│   ├── create_schema.py
│   └── pipeline.py                 # main entry point
├── .env                            # gitignored
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup

### Prerequisites

- Python 3.11+
- Docker Desktop
- A Kaggle account (to download the dataset)

### 1. Clone and set up the virtual environment

```bash
git clone https://github.com/andrewdaekim99/ecommerce-etl.git
cd ecommerce-etl
python -m venv venv
source venv/bin/activate    # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Download the dataset

Grab the "Brazilian E-Commerce Public Dataset by Olist" from Kaggle and drop all the CSV files into `data/raw/`.

### 3. Create the `.env` file

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=etl_user
DB_PASSWORD=etl_pass
```

### 4. Start the stack

```bash
docker-compose up -d
```

This spins up PostgreSQL and Airflow. Give it about 60 seconds to initialize.

### 5. Create the schema and run the pipeline

```bash
cd src
python create_schema.py
python pipeline.py
```

You should see logs for each ETL phase and final row counts per table.

### 6. Access Airflow

Open [http://localhost:8080](http://localhost:8080). Get the admin password from the container logs:

```bash
docker-compose logs airflow | grep password
```

Enable the `ecommerce_etl` DAG in the UI and trigger a run.

## Key Design Decisions

### Load order matters

Parent tables (customers, sellers, products) must be loaded before child tables (orders, order_items, payments, reviews) because of foreign key constraints. If I tried to insert an order for a customer that didn't exist yet, PostgreSQL would reject it. This is the same sequencing problem I solved at Lexim — you can't push a NetSuite sales order until the customer record exists first.

### Idempotency via `ON CONFLICT DO NOTHING`

Every load statement uses `ON CONFLICT (primary_key) DO NOTHING`. This means running the pipeline twice produces the same result as running it once — a second run just skips rows that already exist instead of creating duplicates or crashing.

This matters because real pipelines fail. Network drops, source systems go down, someone kills the process. When you restart, you need to know the retry won't corrupt your data. Idempotency is what makes that safe.

### Explicit transformation logic (no pandas)

Every field is validated and coerced by hand — null checks, type parsing, whitespace stripping, date format handling. I skipped pandas intentionally so the transformation logic is fully visible. This also means every skipped row gets logged with a reason, so if row counts drop unexpectedly I know exactly where and why.

### Composite primary keys handled separately

`order_items`, `order_payments`, and `order_reviews` all have composite primary keys. Because the generic bulk_upsert helper only handles single-column conflicts, these three tables get their own dedicated load functions. Small design tradeoff — could have generalized further, but the explicit version is clearer to read.

## Sample Query Output

### Total revenue by month (delivered orders)

```
   month    | total_orders | gross_revenue
------------+--------------+---------------
 2017-01-01 |          747 |     138488.04
 2017-02-01 |         1653 |     291908.01
 2017-03-01 |         2546 |     449763.63
 2017-04-01 |         2303 |     417022.09
 2017-05-01 |         3546 |     592916.72
```

### Late delivery rate by month

```
   month    | total_delivered | late_count | late_pct
------------+-----------------+------------+----------
 2017-01-01 |             747 |         55 |      7.4
 2017-02-01 |            1653 |        132 |      8.0
 2017-03-01 |            2546 |        158 |      6.2
```

### Repeat purchase rate

```
 total_customers | repeat_customers | repeat_rate_pct
-----------------+------------------+-----------------
           96096 |             2997 |             3.1
```

## What I'd Add Next

- **dbt for transformations** — The current transformations happen in Python. Moving them into dbt models would make the pipeline more testable, versioned, and closer to how modern data stacks actually work in production.
- **A dashboard** — Wiring the reporting queries into Metabase or Superset so the insights are actually visible instead of living in a `.sql` file.
- **Incremental loading** — Right now the pipeline re-processes the full dataset each run. Adding a `last_processed_at` watermark would only process new records, which is how you'd need to run this at real scale.
- **Cloud deployment** — Moving the whole stack to AWS with S3 as the raw file source, RDS for PostgreSQL, and MWAA for Airflow. Would also give me a reason to write proper CI/CD around the DAGs.
- **Data quality tests** — Adding Great Expectations or dbt tests to catch schema drift and validate business rules automatically instead of relying on the transform logs.

## Contact

Andrew Kim — [LinkedIn](https://www.linkedin.com/in/andrew-kim-b6b0ab353/) — andrewd1kim@gmail.com
