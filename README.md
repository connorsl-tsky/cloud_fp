# cloud_fp
Intro to Cloud Computing final project
Abhishek Rautela, Connor Slutsky

# Info
 - Flask Python backend, HTML/CSS/Vanilla JS frontend (see `templates/` and `static/`)
 - Entrypoint is `app.py`
 - SQLite for local development, Azure SQL DB for prod
 - Auto deploys to Azure on pushes to `main`
 - `sqlalchemy` python package for code-based DBMS interaction. It's an ORM (?) that kinda acts like an intermediary between the DBMS and queries - so I think it auto-translates SQL to the proper dialect depending on the DBMS used (SQLite and Azure SQL DB have different SQL dialects, so `sqlalchemy` auto translates between the two). There's a test query in app.py.

# Setup
 - set up a virtual environment `python -m venv .venv`
 - install dependencies (make sure venv is active) - `pip install -r requirements.txt`
 - download `400_households.csv` `400_products.csv` `400_transactions.csv` from Canvas
 - run `transform.py` to produce `households.csv` `products.csv` and `transactions.csv` - filtered to last week of the given months and formatted appropriately
 - run `init_db.sh` to init a local sqlite db called `local.db`
   - if you don't have sqlite installed (check with `sqlite3 --version`), you can install on Windows with `winget install SQLite.SQLite`
   - NOTE: I didn't test the init super rigorously, so there might be some bugs/discrepancies between local db and Azure DB
 - add a `.env` file that contains the line `DATABASE_URL=sqlite:///local.db`
 - run the app with `python app.py` and open http://127.0.0.1:5000

# Pages
 - `/` - login form (username, password, email), then `/home` with links to every page
 - `/hshd-10` - joined data for HSHD_NUM 10, sorted as the instructions say
 - `/hshd-query` - same thing for any HSHD_NUM
 - `/data-upload` - upload a CSV in the same format as the `400_*.csv` files. It's cleaned like `transform.py` and replaces that table
 - `/dashboard` - dashboard of various metrics and business insights
 - `/product-frequency` - identifies which products are often sold together and should be placed togather
 - `/at-risk-customer` - analysis to determine what to do about customer churn
 - all SQL is in `queries.py`

# For Azure
 - set `DATABASE_URL` in the App Service settings, or the app won't start
 - check the queries in `queries.py` work on Azure

# Reminders

 - My Azure SQL DB only has 100,000 seconds of compute per month (now 97k). As a result, please do development on a local SQLite instance, to not use up seconds before the graders look at the project. 
   - Use transform.py to properly filter and format the data downloaded from the Canvas assignment page (`400_households.csv`, `400_products.csv`, and `400_transactions.csv`), and maybe double check the database by comparing datatypes with the schemas below
   - SQLite uses a different SQL dialect than Azure (Azure's is called T-SQL I believe), so before the due date we will need to translate the queries. It'll be easier if all queries are kept in one file
   - Do not commit the SQLite DB to github - it'll probably be 100s of MB
 - For any ML tasks - train a `sklearn` model locally and save weights with `joblib`. We will not use a Cloud-based solution for ML because I don't think it's free. We will upload the `sklearn` weights to github, and the production app will load these weights instead of training the model to save on compute and to reduce cost
 - Use a .env file for any DB credential stuff. I can set environment variables in the Azure portal to the Azure SQL DB values
 - Let the backend only worry about data querying, processing, and transfer. Don't do any heavy processing on the server to save on cloud compute resources, and instead do heavier computing (e.g. chart processing) on the client
   - This means to use JavaScript libraries for charts such as Chart.js or Plotly.js

# Schemas:

households:
 - HSHD_ID - PK, smallint, not null
 - HSHD_NUM - smallint, not null
 - L - bit, not null
 - AGE_RANGE - nvarchar(50), null
 - MARITAL - nvarchar(50), null
 - INCOME_RANGE - nvarchar(50), null
 - HOMEOWNER - nvarchar(50), null
 - HSHD_COMPOSITION - nvarchar(50), null
 - HH_SIZE - nvarchar(50) null
 - CHILDREN - tinyint, null

<br>
<br>

products:
 - PRODUCT_ID - primary key, int, not null
 - PRODUCT_NUM - int, not null
 - DEPARTMENT - nvarchar(50), not null
 - COMMODITY - nvarchar(50), not null
 - BRAND_TY - nvarchar(50), not null
 - NATURAL_ORGANIC_FLAG - nvarchar(50), not null

<br>
<br>

transactions:  
**Note:** about 100 rows (out of hundreds of thousands) were not imported correctly for a reason I don't know when importing to Azure. So development results may be different from production
 - TRANS_ID - PK, int, not null
 - BASKET_NUM - int, not null
 - HSHD_NUM - int, not null
 - PRODUCT_NUM - int, not null
 - SPEND - float, null
 - UNITS - tinyint, null
 - STORE_R - nvarchar(50), not null
 - WEEK_NUM - tinyint, not null
 - DAY - tinyint, not null
 - MONTH - tinyint, not null
 - YEAR - smallint, not null

