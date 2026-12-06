import os
from flask import Flask, render_template, jsonify, request, redirect, session
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash # check and generate password hashes
import pandas as pd

import queries
from transform import clear_whitespace, clean_transactions

app = Flask(__name__)

load_dotenv()

# set cookie 
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)

#close connection after request to prevent uncessary azure usage
engine = create_engine(os.environ["DATABASE_URL"], poolclass=NullPool)

# ID column for each table, used by the upload page
ID_COLUMNS = {"households": "HSHD_ID", "products": "PRODUCT_ID", "transactions": "TRANS_ID"}

@app.route("/")
def index():
    if "username" not in session:
        return redirect("/login")
    return render_template("welcome.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    # start and close conn, min usage
    with engine.begin() as conn:
        taken = conn.execute(text(queries.USERNAME_OR_EMAIL_TAKEN),
                             {"username": username, "email": email}).first()
        if not taken:
            conn.execute(text(queries.INSERT_USER), {
                "username": username,
                "email": email,
                "password_hash": generate_password_hash(password),
            })

    if taken:
        return render_template("register.html", error="Username or email already taken.")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]
    with engine.connect() as conn:
        user = conn.execute(text(queries.GET_USER_BY_USERNAME),
                            {"username": username}).first()
    # conn closed since everything needing db done
    if user and check_password_hash(user.PASSWORD_HASH, password):
        session["username"] = user.USERNAME
        session["email"] = user.EMAIL
        return redirect("/")
    return render_template("login.html", error="Wrong username or password.")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/search")
def search():
    hshd_num = request.args.get("hshd_num", type=int)  # None if blank or not a number
    if hshd_num is None:
        return render_template("search.html")

    with engine.connect() as conn:
        rows = conn.execute(text(queries.HOUSEHOLD_SEARCH),
                            {"hshd_num": hshd_num}).fetchall()
    return render_template("search.html", hshd_num=hshd_num, rows=rows)

@app.route("/household10")
def household10():
    with engine.connect() as conn:
        rows = conn.execute(text(queries.HOUSEHOLD_SEARCH),
                            {"hshd_num": 10}).fetchall()
    return render_template("search.html", hshd_num=10, rows=rows, fixed=True)

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "GET":
        return render_template("upload.html")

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
    return render_template("upload.html", message=f"Loaded {len(df)} rows into {table}")

@app.route("/api/hello")
def hello():
    return jsonify(message="Hello from Flask")

# example of what a database query looks like
# (currently unhooked to prevent unneeded database running)
# @app.route("/api/test")
def test():
    load_dotenv()
    engine = create_engine(os.environ["DATABASE_URL"])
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