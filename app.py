import os
import threading
from flask import Flask, render_template, jsonify, request, redirect, url_for
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv
import pandas as pd
import numpy as np

import queries
from transform import clear_whitespace, clean_transactions

app = Flask(__name__)

load_dotenv()

# one engine for the whole app. NullPool means no connection stays open:
# each `with engine.connect()` block opens one and closes it at the end
engine = create_engine(os.environ["DATABASE_URL"], poolclass=NullPool)

# ID column for each table, used by the upload page
ID_COLUMNS = {"households": "HSHD_ID", "products": "PRODUCT_ID", "transactions": "TRANS_ID"}

def wake_db():
    """tiny query to wake up db so other pages dont crash if db asleep"""
    try:
        with engine.connect() as conn:
            conn.execute(text(queries.WAKE_DB))
    except Exception:
        pass

# I'm just keeping login info as global variables since actual authentication is really not necessary for a project like this
username = ""
password = ""
email = ""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        global username, password, email
        username = request.form["username"]
        password = request.form["password"]
        email = request.form["email"]
        # wake db in separate thread so it doesn't block the redirect to home 
        threading.Thread(target=wake_db, daemon=True).start()
        return redirect(url_for("home"))
    return render_template("index.html")

# home page with links to the other webpages
@app.route("/home")
def home():
    return render_template("home.html", username=username, email=email)

# Q3 - all transaction info for household 10
@app.route("/hshd-10")
def hshd10():
    with engine.connect() as conn:
        rows = conn.execute(text(queries.HOUSEHOLD_SEARCH),
                            {"hshd_num": 10}).fetchall()
    return render_template("hshd_10.html", rows=rows)

# Q4 - input any HSHD # and get all transaction info for that household like in Q3, or display not found
@app.route("/hshd-query")
def hshd_query():
    hshd_num = request.args.get("hshd_num", type=int)  # None if blank or not a number
    if hshd_num is None:
        return render_template("hshd_query.html")

    with engine.connect() as conn:
        rows = conn.execute(text(queries.HOUSEHOLD_SEARCH),
                            {"hshd_num": hshd_num}).fetchall()
    return render_template("hshd_query.html", hshd_num=hshd_num, rows=rows)

# Q5 - upload a CSV in the same format as the 400_*.csv files. replaces that table
@app.route("/data-upload", methods=["GET", "POST"])
def data_upload():
    if request.method == "GET":
        return render_template("data_upload.html")

    table = request.form["table"]
    df = pd.read_csv(request.files["file"])
    # same cleanup as transform.py
    if table == "transactions":
        df = clean_transactions(df)
    else:
        df = clear_whitespace(df)

    # replace the table, deletes old stuff
    with engine.begin() as conn:
        conn.execute(text(queries.DELETE_ALL[table]))
        df.to_sql(table, conn, if_exists="append", index_label=ID_COLUMNS[table])
    return render_template("data_upload.html", message=f"Loaded {len(df)} rows into {table}")

# Q6 - dashboard. queries only add things up, the charts are drawn in the browser with Chart.js
REGIONS = ["ALL", "CENTRAL", "EAST", "SOUTH", "WEST"]

def percent_change(new, old):
    return round(100 * (new - old) / old, 1)

@app.route("/dashboard")
def dashboard():
    region = request.args.get("region", "ALL")
    if region not in REGIONS:
        region = "ALL"
    params = {"region": region}

    # one connection for all the dashboard queries, closed at the end of the block
    with engine.connect() as conn:
        kpis = conn.execute(text(queries.DASH_KPIS), params).first()
        by_year = conn.execute(text(queries.DASH_KPIS_BY_YEAR), params).fetchall()
        by_month = conn.execute(text(queries.DASH_SPEND_BY_MONTH), params).fetchall()
        by_dept = conn.execute(text(queries.DASH_SPEND_BY_DEPARTMENT), params).fetchall()
        by_commodity = conn.execute(text(queries.DASH_SPEND_BY_COMMODITY), params).fetchall()
        by_brand = conn.execute(text(queries.DASH_SPEND_BY_BRAND), params).fetchall()
        by_loyalty = conn.execute(text(queries.DASH_SPEND_BY_LOYALTY), params).fetchall()
        by_size = conn.execute(text(queries.DASH_SPEND_BY_HH_SIZE), params).fetchall()

    # KPI cards, each with the change from the first year to the last year
    first = by_year[0]
    last = by_year[-1]
    avg_basket = kpis.total_spend / kpis.baskets
    kpi_cards = [
        {"label": "Total spend", "value": f"${kpis.total_spend:,.0f}",
         "change": percent_change(last.total_spend, first.total_spend)},
        {"label": "Households", "value": f"{kpis.households:,}",
         "change": percent_change(last.households, first.households)},
        {"label": "Baskets", "value": f"{kpis.baskets:,}",
         "change": percent_change(last.baskets, first.baskets)},
        {"label": "Average basket", "value": f"${avg_basket:.2f}",
         "change": percent_change(last.total_spend / last.baskets, first.total_spend / first.baskets)},
    ]

    # spend by month: one list of 5 numbers (Aug-Dec) per year
    month_series = {}
    for r in by_month:
        if r.YEAR not in month_series:
            month_series[r.YEAR] = []
        month_series[r.YEAR].append(round(r.spend))

    # loyalty is Y/N locally and True/False on Azure
    loyalty = []
    for r in by_loyalty:
        if str(r.L).upper() in ("Y", "TRUE", "1"):
            label = "Loyalty members"
        else:
            label = "Non-members"
        loyalty.append([label, round(r.spend / r.households)])
    loyalty.sort()

    # missing household size is 'null' locally and NULL on Azure, show it last as Unknown
    sizes = []
    unknown = None
    for r in by_size:
        value = round(r.spend / r.households)
        if r.HH_SIZE in (None, "null"):
            unknown = ["Unknown", value]
        else:
            sizes.append([r.HH_SIZE, value])
    if unknown:
        sizes.append(unknown)

    data = {
        "months": ["Aug", "Sep", "Oct", "Nov", "Dec"],
        "month_series": month_series,
        "departments": [[r.DEPARTMENT, round(r.spend)] for r in by_dept],
        "commodities": [[r.COMMODITY, round(r.spend)] for r in by_commodity[:7]],
        "brands": [[r.BRAND_TY, round(r.spend)] for r in by_brand],
        "loyalty": loyalty,
        "sizes": sizes,
    }
    return render_template("dashboard.html", data=data, regions=REGIONS, region=region,
                           kpi_cards=kpi_cards, first_year=first.YEAR)

# Q7 - answers product frequency question 'what products/product categories are commonly purchased together?'
@app.route("/product-frequency")
def product_frequency():
    # top 10 category pairs that show up in the same basket
    with engine.connect() as conn:
        rows = conn.execute(text(queries.PRODUCT_PAIRS)).fetchmany(10)
        total = conn.execute(text(queries.TOTAL_BASKETS)).scalar()
    # % of all baskets that have both categories
    pairs = [[r.item1 + " + " + r.item2, round(100 * r.baskets / total, 1)] for r in rows]
    return render_template("product_frequency.html", pairs=pairs)

# TODO For Q8 - answers at risk customer questoin 'which customers may be at risk of disengaging with store?'
@app.route("/at-risk-customer")
def at_risk_customer():
    # get rows grouped by household and month -> count transactions, money spent    
    with engine.connect() as conn:
        result = conn.execute(text(queries.MONTH_SUMMARY))
    
        # turn rows into df
        months = pd.DataFrame(result.fetchall(), columns=result.keys())
    
    # determine avg spending and num transactions
    avg_spending = months["AVG_SPEND"].mean()
    avg_trans = months["AVG_TRANS_PMONTH"].mean()

    # add column to determine if at risk
    months["AT_RISK"] = (months["AVG_SPEND"] < avg_spending/2) & (months["AVG_TRANS_PMONTH"] < avg_trans/2)
    num_at_risk = len(months[months["AT_RISK"] == True])
    num_nar = len(months[months["AT_RISK"] == False]) # nar = not at risk

    # compare some stats for at risk vs. not at risk
    # loyalty
    at_risk_l_p = len(months[(months["AT_RISK"] == True) & ((months["L"] == 'Y') | (months["L"] == True))]) / num_at_risk
    nar_l_p = len(months[(months["AT_RISK"] == False) & ((months["L"] == 'Y') | (months["L"] == True))]) / num_nar

    # age range
    age_range_categories = ['19-24', '25-34', '35-44', '45-54', '55-64', '65-74', '75+', 'null']
    at_risk_age_p = np.array([len(months[(months["AT_RISK"] == True) & (months["AGE_RANGE"] == val)]) for val in age_range_categories])
    nar_age_p = np.array([len(months[(months["AT_RISK"] == False) & (months["AGE_RANGE"] == val)]) for val in age_range_categories])
    totals = at_risk_age_p + nar_age_p
    at_risk_age_p = list(at_risk_age_p / totals)
    nar_age_p = list(nar_age_p / totals)

    return render_template("at_risk_customer.html",loyalty=[at_risk_l_p, nar_l_p], age=[at_risk_age_p, nar_age_p])

if __name__ == "__main__":
    app.run(debug=True)
