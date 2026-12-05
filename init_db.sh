# install sqlite3 with `winget install SQLite.SQLite` if on windows
# make sure to run transform.py first

sqlite3 local.db ".read init.sql" \
".mode csv" \
".import --skip 1 transactions.csv transactions" \
".import --skip 1 products.csv products" \
".import --skip 1 households.csv households"