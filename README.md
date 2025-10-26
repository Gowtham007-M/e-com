markdown# E-Commerce Revenue Analysis Dashboard

A **modular, end-to-end analytics pipeline** for generating, processing, and visualizing e-commerce revenue trends using **Python, PostgreSQL, Streamlit, and Plotly**.

> **No CSV files. Real database. Real scalability.**

---

## Quick Start (Windows PowerShell)

```powershell
# 1. Clone & enter folder
git clone <your-repo-url>
cd e-com

# 2. Create virtual environment
python -m venv myenv
.\myenv\Scripts\Activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up PostgreSQL (see below)

# 5. Run full pipeline
python 01_data_generation.py
python 02_data_processing.py
streamlit run 03_streamlit_dashboard.py
Open in browser: http://localhost:8501

Project Structure
texte-com/
├── .env                          # DB credentials (never commit!)
├── 01_data_generation.py         # Generates 50K transactions → PostgreSQL
├── 02_data_processing.py         # Aggregates: monthly, category, country, etc.
├── 03_streamlit_dashboard.py     # Interactive dashboard (auto-runs pipeline)
├── requirements.txt              # Python packages
├── myenv/                        # Virtual environment
└── README.md                     # This file

No CSV files. All data stored in PostgreSQL.


Features
FeatureDescriptionSynthetic Data50K transactions (2022–2023), 7 countries, 7 categoriesPostgreSQL BackendReal ACID-compliant databaseAuto-PipelineDashboard runs 01_ & 02_ if data missingInteractive FiltersDate range, category, countryKPIsTotal Revenue, MoM Growth, AOV, TransactionsCountry Analytics (CA)Revenue, AOV, Transactions, Monthly TrendsTop Products & CustomersRanked visualsResponsive ChartsPlotly + StreamlitSecure Config.env file for DB credentials

Setup PostgreSQL (Windows)

Download & Install:
https://www.postgresql.org/download/windows/
→ Choose PostgreSQL Server + pgAdmin
During install:

Port: 5432
Password: admin123 (or your choice)


Create DB & User (via psql in PowerShell):

powershell# Add psql to PATH (one-time)
$env:PATH += ";C:\Program Files\PostgreSQL\16\bin"

# Login
psql -U postgres
sqlCREATE DATABASE ecommerce_db;
CREATE USER ecommerce_user WITH PASSWORD 'securepass123';
GRANT ALL PRIVILEGES ON DATABASE ecommerce_db TO ecommerce_user;
\c ecommerce_db
GRANT ALL ON SCHEMA public TO ecommerce_user;
\q

Create .env file in project root:

envDB_USER=ecommerce_user
DB_PASS=securepass123
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_db

Modular Scripts

ScriptPurpose01_data_generation.pyGenerates 50K transactions → raw_transactions table02_data_processing.pyCreates analytics tables: monthly_revenue, country_revenue, etc.03_streamlit_dashboard.pyFull dashboard with auto-pipeline and Country Analytics (CA)

Dashboard auto-runs missing steps! Just run streamlit run 03_streamlit_dashboard.py


Dashboard Highlights
Key Performance Indicators

Total Revenue
Avg Monthly Revenue
Total Transactions
Avg Transaction Value
MoM Growth %

Charts

Monthly Revenue Trend (line)
Category Performance (multi-line)
Revenue by Country (bar)
AOV by Country (bar)
Transactions by Country (bar)
Quarterly Comparison (bar)
Top 10 Products (horizontal bar)
Top 10 Customers (bar)
Interactive Country Trend (select country → monthly line)


Customization


Want to...HowChange data volumeEdit num_transactions in 01_data_generation.pyAdd categoriesModify product_categories listUse real dataInsert into raw_transactions with same schemaChange colorsEdit line=dict(color=...) in chart functionsAdd new metricsExtend 02_data_processing.py + add to dashboard

Requirements (requirements.txt)
txtpandas>=1.5.0
numpy>=1.23.0
plotly>=5.14.0
streamlit>=1.25.0
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
python-dotenv>=1.0.0
Install with:
powershellpip install -r requirements.txt

FAQ
Q: Can I use this with real e-commerce data?
A: Yes! Insert your data into raw_transactions table with columns:
sqlinvoice_no, invoice_date, stock_code, product_name, quantity,
unit_price, customer_id, country, revenue, category
Q: Dashboard says "No data found"?
A: It will auto-run 01_ and 02_ scripts. Just wait!
Q: How to refresh data?
A: Click browser refresh → pipeline re-runs if needed.
Q: Can I deploy this?
A: Yes! Use:

Streamlit Community Cloud (with Neon Postgres)
Docker + PostgreSQL
Render / Fly.io


Tech Stack
LayerTechData GenPython + NumPyDatabasePostgreSQLProcessingPandas + SQLAlchemyFrontendStreamlitChartsPlotlyConfig.env + python-dotenv

Credits
Created by GOWTHAM © 2025
Open-source for learning, portfolios, and real business use.

Star this repo if you found it useful!
Contributions welcome: bug fixes, new charts, Docker setup, etc.

text---

### Final Files You Should Have
e-com/
├── .env
├── 01_data_generation.py
├── 02_data_processing.py
├── 03_streamlit_dashboard.py
├── requirements.txt
├── README.md                  ← (this updated version)
└── myenv/
text---

**You’re now running a professional, database-backed analytics dashboard!**

Let me know if you want:
- `Dockerfile` + `docker-compose.yml`
- GitHub Actions CI/CD
- Export to PDF
- Dark mode toggle
- User login

Keep building!