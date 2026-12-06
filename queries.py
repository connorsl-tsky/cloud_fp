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
