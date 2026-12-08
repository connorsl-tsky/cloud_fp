"""
store all queries here so they can be called from app.py easily
"""

# household 10 + household query pages: join households + transactions + products for one household
# sorted by HSHD_NUM → BASKET_NUM → DATE → PRODUCT_NUM → DEPARTMENT → COMMODITY
HOUSEHOLD_SEARCH = """
    SELECT h.HSHD_NUM, t.BASKET_NUM, t.YEAR, t.MONTH, t.DAY, t.PRODUCT_NUM,
           p.DEPARTMENT, p.COMMODITY, t.SPEND, t.UNITS, t.STORE_R,
           p.BRAND_TY, p.NATURAL_ORGANIC_FLAG,
           h.L, h.AGE_RANGE, h.INCOME_RANGE, h.HH_SIZE, h.CHILDREN
    FROM households h
    JOIN transactions t ON t.HSHD_NUM = h.HSHD_NUM
    JOIN products p ON p.PRODUCT_NUM = t.PRODUCT_NUM
    WHERE h.HSHD_NUM = :hshd_num
    ORDER BY h.HSHD_NUM, t.BASKET_NUM, t.YEAR, t.MONTH, t.DAY,
             t.PRODUCT_NUM, p.DEPARTMENT, p.COMMODITY
"""

# data upload page: clear table before csv load
DELETE_ALL = {
    "households": "DELETE FROM households",
    "products": "DELETE FROM products",
    "transactions": "DELETE FROM transactions",
}

# login: tiny query to wake the Azure DB up if it's paused
WAKE_DB = "SELECT 1"

# dashboard queries
DASH_KPIS = """
    SELECT SUM(SPEND) AS total_spend,
           COUNT(DISTINCT HSHD_NUM) AS households,
           COUNT(DISTINCT BASKET_NUM) AS baskets
    FROM transactions
    WHERE :region = 'ALL' OR STORE_R = :region
"""

# same numbers split by year for the "vs 2018" change on each KPI card
DASH_KPIS_BY_YEAR = """
    SELECT YEAR, SUM(SPEND) AS total_spend,
           COUNT(DISTINCT HSHD_NUM) AS households,
           COUNT(DISTINCT BASKET_NUM) AS baskets
    FROM transactions
    WHERE :region = 'ALL' OR STORE_R = :region
    GROUP BY YEAR
    ORDER BY YEAR
"""

DASH_SPEND_BY_MONTH = """
    SELECT YEAR, MONTH, SUM(SPEND) AS spend
    FROM transactions
    WHERE :region = 'ALL' OR STORE_R = :region
    GROUP BY YEAR, MONTH
    ORDER BY YEAR, MONTH
"""

DASH_SPEND_BY_DEPARTMENT = """
    SELECT p.DEPARTMENT, SUM(t.SPEND) AS spend
    FROM transactions t
    JOIN products p ON p.PRODUCT_NUM = t.PRODUCT_NUM
    WHERE :region = 'ALL' OR t.STORE_R = :region
    GROUP BY p.DEPARTMENT
    ORDER BY spend DESC
"""

DASH_SPEND_BY_COMMODITY = """
    SELECT p.COMMODITY, SUM(t.SPEND) AS spend
    FROM transactions t
    JOIN products p ON p.PRODUCT_NUM = t.PRODUCT_NUM
    WHERE :region = 'ALL' OR t.STORE_R = :region
    GROUP BY p.COMMODITY
    ORDER BY spend DESC
"""

DASH_SPEND_BY_BRAND = """
    SELECT p.BRAND_TY, SUM(t.SPEND) AS spend
    FROM transactions t
    JOIN products p ON p.PRODUCT_NUM = t.PRODUCT_NUM
    WHERE :region = 'ALL' OR t.STORE_R = :region
    GROUP BY p.BRAND_TY
"""

DASH_SPEND_BY_LOYALTY = """
    SELECT h.L, SUM(t.SPEND) AS spend, COUNT(DISTINCT t.HSHD_NUM) AS households
    FROM transactions t
    JOIN households h ON h.HSHD_NUM = t.HSHD_NUM
    WHERE :region = 'ALL' OR t.STORE_R = :region
    GROUP BY h.L
"""

DASH_SPEND_BY_HH_SIZE = """
    SELECT h.HH_SIZE, SUM(t.SPEND) AS spend, COUNT(DISTINCT t.HSHD_NUM) AS households
    FROM transactions t
    JOIN households h ON h.HSHD_NUM = t.HSHD_NUM
    WHERE :region = 'ALL' OR t.STORE_R = :region
    GROUP BY h.HH_SIZE
    ORDER BY h.HH_SIZE
"""

# product frequency page: count how many baskets have each pair of categories
PRODUCT_PAIRS = """
    WITH basket_items AS (
        SELECT DISTINCT t.BASKET_NUM, p.COMMODITY
        FROM transactions t
        JOIN products p ON p.PRODUCT_NUM = t.PRODUCT_NUM
    )
    SELECT a.COMMODITY AS item1, b.COMMODITY AS item2, COUNT(*) AS baskets
    FROM basket_items a
    JOIN basket_items b ON a.BASKET_NUM = b.BASKET_NUM AND a.COMMODITY < b.COMMODITY
    GROUP BY a.COMMODITY, b.COMMODITY
    ORDER BY baskets DESC
"""

# product frequency page: total baskets, to turn pair counts into a %
TOTAL_BASKETS = "SELECT COUNT(DISTINCT BASKET_NUM) FROM transactions"

# at risk
MONTH_SUMMARY = """
    SELECT t.HSHD_NUM, COUNT(*)/10.0 AS AVG_TRANS_PMONTH, SUM(t.SPEND)/10.0 AS AVG_SPEND, h.L, h.AGE_RANGE
    FROM transactions t
    JOIN households h ON h.HSHD_NUM=t.HSHD_NUM
    GROUP BY t.HSHD_NUM, h.L, h.AGE_RANGE;
"""