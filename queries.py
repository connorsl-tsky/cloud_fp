"""
store all queries here so they can be called from app.py easily
"""

# login page: search by username
GET_USER_BY_USERNAME = """
    SELECT USERNAME, EMAIL, PASSWORD_HASH
    FROM users
    WHERE USERNAME = :username
"""

# register page: check user/email available
USERNAME_OR_EMAIL_TAKEN = """
    SELECT USERNAME, EMAIL
    FROM users
    WHERE USERNAME = :username OR EMAIL = :email
"""

# register page: save to db
INSERT_USER = """
    INSERT INTO users (USERNAME, EMAIL, PASSWORD_HASH)
    VALUES (:username, :email, :password_hash)
"""

# search page: join households + transactions + products for one household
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

# upload page: clear table before csv load
DELETE_ALL = {
    "households": "DELETE FROM households",
    "products": "DELETE FROM products",
    "transactions": "DELETE FROM transactions",
}
