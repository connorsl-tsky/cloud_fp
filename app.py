import os
from flask import Flask, render_template, jsonify, request, redirect, url_for
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

app = Flask(__name__)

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
        return redirect(url_for("home"))
    return render_template("index.html")

# home page with links to the other webpages
@app.route("/home")
def home():
    return render_template("home.html", username=username, password=password, email=email)

# TODO For Q3 - gets all transaction info for household id 10
@app.route("/hshd-10")
def hshd10():
    return render_template("hshd_10.html")

# TODO For Q4 - can input any HSHD # and get all transaction info for that household like in Q3. or display not found
@app.route("/hshd-query")
def hshd_query():
    return render_template("hshd_query.html")

# TODO For Q5 - can upload data that matches schemas into transactions (or any table?) in DBMS. send error if improper format
@app.route("/data-upload")
def data_upload():
    return render_template("data_upload.html")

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