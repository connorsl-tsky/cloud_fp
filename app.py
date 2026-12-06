import os
from flask import Flask, render_template, jsonify
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

app = Flask(__name__)

# TODO handle basic user login, no DBMS interaction just do everything server-side (and maybe display profile info)
# TODO add links to this page (or the post-login page) to the other webpages defined below
@app.route("/")
def index():
    return render_template("index.html")

# TODO For Q3 - gets all transaction info for household id 10
@app.route("/hshd-10")
def hshd10():
    pass 

# TODO For Q4 - can input any HSHD # and get all transaction info for that household like in Q3. or display not found
@app.route("/hshd-query")
def hshd_query():
    pass 

# TODO For Q5 - can upload data that matches schemas into transactions (or any table?) in DBMS. send error if improper format
@app.route("/data-upload")
def data_upload():
    pass

# TODO For Q6 - dashboard - we choose what to display / what questions we want to answer
@app.route("/dashboard")
def dashboard():
    pass

# TODO For Q7 - answers product frequency question 'what products/product categories are commonly purchased together?'
@app.route("/product-frequency")
def product_frequency():
    pass

# TODO For Q8 - answers at risk customer questoin 'which customers may be at risk of disengaging with store?'
@app.route("/at-risk-customer")
def at_risk_customer():
    pass

# TODO delete when we have at least one real function - this is just to make sure the server works appropriately
@app.route("/api/hello")
def hello():
    return jsonify(message="Hello from Flask")

# example of what a database query looks like
# TODO delete when not needed anymore
@app.route("/api/test")
def test():
    # TODO move following two lines to beginning of server code
    load_dotenv()
    engine = create_engine(os.environ["DATABASE_URL"])
    query = text("""
        SELECT MONTH, COUNT(*) AS n
        FROM transactions
        WHERE YEAR = :year
        GROUP BY MONTH
        ORDER BY MONTH
    """)
    # TODO - does this block of code close the connection? the connection should be closed after each query to prevent unneeded db running
    with engine.connect() as conn:
        rows = conn.execute(query, {"year": 2018}).fetchall()
    output = [list(row) for row in rows]
    return jsonify(rows=output)

if __name__ == "__main__":
    app.run(debug=True)