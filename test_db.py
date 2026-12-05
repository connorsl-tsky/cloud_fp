import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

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

for row in rows:
    print(row.MONTH, row.n)

"""
expected output:
8 8462
9 8638
10 8893
11 7984
12 7925
"""