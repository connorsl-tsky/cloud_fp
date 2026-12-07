import os
import threading
from flask import Flask, render_template, jsonify, request, redirect, url_for
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv
import pandas as pd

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
    return render_template("home.html", username=username, password=password, email=email)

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

# TODO For Q6 - dashboard - we choose what to display / what questions we want to answer
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# TODO For Q7 - answers product frequency question 'what products/product categories are commonly purchased together?'
@app.route("/product-frequency")
def product_frequency():
    return render_template("product_frequency.html")

# TODO For Q8 - answers at risk customer questoin 'which customers may be at risk of disengaging with store?'
@app.route("/at-risk-customer")
def at_risk_customer():
    return render_template("at_risk_customer.html")

# TODO delete when we have at least one real function - this is just to make sure the server works appropriately
@app.route("/api/hello")
def hello():
    return jsonify(message="Hello from Flask")

# example of what a database query looks like
# TODO delete when not needed anymore
@app.route("/api/test")
def test():
    # uses the shared engine at the top, and the `with` block closes the connection
    query = text("""
        SELECT MONTH, COUNT(*) AS n
        FROM transactions
        WHERE YEAR = :year
        GROUP BY MONTH
        ORDER BY MONTH
    """)
    with engine.connect() as conn:
        rows = conn.execute(query, {"year": 2018}).fetchall()
    output = [list(row) for row in rows]
    return jsonify(rows=output)

if __name__ == "__main__":
    app.run(debug=True)
