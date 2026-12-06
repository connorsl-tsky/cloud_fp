CREATE TABLE IF NOT EXISTS households (
    HSHD_ID smallint PRIMARY KEY,
    HSHD_NUM smallint NOT NULL,
    L bit NOT NULL,
    AGE_RANGE nvarchar(50),
    MARITAL nvarchar(50), 
    INCOME_RANGE nvarchar(50),
    HOMEOWNER nvarchar(50),
    HSHD_COMPOSITION nvarchar(50),
    HH_SIZE nvarchar(50),
    CHILDREN tinyint 
);

CREATE TABLE IF NOT EXISTS products (
    PRODUCT_ID int PRIMARY KEY,
    PRODUCT_NUM int NOT NULL,
    DEPARTMENT nvarchar(50) NOT NULL,
    COMMODITY nvarchar(50) NOT NULL,
    BRAND_TY nvarchar(50) NOT NULL,
    NATURAL_ORGANIC_FLAG nvarchar(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    TRANS_ID int PRIMARY KEY,
    BASKET_NUM int NOT NULL,
    HSHD_NUM int NOT NULL,
    PRODUCT_NUM int NOT NULL,
    SPEND float,
    UNITS tinyint NULL,
    STORE_R nvarchar(50) NOT NULL,
    WEEK_NUM tinyint NOT NULL,
    DAY tinyint NOT NULL,
    MONTH tinyint NOT NULL,
    YEAR smallint NOT NULL
);

-- azure sql query
-- CREATE TABLE users (
--     USER_ID int IDENTITY(1,1) PRIMARY KEY,
--     USERNAME nvarchar(50) NOT NULL UNIQUE,
--     EMAIL nvarchar(255) NOT NULL UNIQUE,
--     PASSWORD_HASH nvarchar(255) NOT NULL
-- );

CREATE TABLE IF NOT EXISTS users (
    USER_ID INTEGER PRIMARY KEY, -- identifier
    USERNAME nvarchar(50) NOT NULL UNIQUE, 
    EMAIL nvarchar(255) NOT NULL UNIQUE, 
    PASSWORD_HASH nvarchar(255) NOT NULL -- store password hash for security
);
