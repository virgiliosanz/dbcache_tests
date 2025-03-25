#!/usr/bin/env python3

# Loading data...
num_customers = 1000
num_employees = 4
num_suppliers = 5
num_categories = 10
num_products = 500
max_suppliers_per_product = num_suppliers

num_stores = 5
max_stores_per_product = num_stores
max_stock = 100

# Simulation...
navigating_procs = 50  # simulatenous number of customers navigating
navigating_max_seconds_in_page = 1  # number seconds a user stays in a page
navigating_max_products_seen = 5  # number of products a user clicks in a list

buying_procs = 5  # simultaneous number of customers buying
buying_max_seconds_between = 10  # one sell each X seconds
buying_max_products_per_sell = 5  # Max number of products per sell and users
buying_max_per_product = 4

review_procs = 5  # simultaneous number of customers reviewing products
review_max_seconds_between = 10  # one review each X seconds
review_max_products = 5  # max products review per user session

shipping_procs = 2  # number of shop employees shipping products
shipping_max_seconds_between = 20  # Seconds between shipping

restocking_procs = 1  # number of shop employees reestocking producs
restocking_max_seconds_betwen = 20  # Seconds between reestocking
restocking_min_products_per_store = 50

marketing_procs = 2  # Marketing people reporting
marketing_max_seconds_betwen = 2  # Seconds between reestocking

ship_statuses = ["shipped", "transit", "delivered"]


pool_size = (
    navigating_procs
    + buying_procs
    + review_procs
    + shipping_procs
    + restocking_procs
    + marketing_procs
    + 1
)
max_overflow = 0

dbs = {
    "db2": {
        "host": "localhost",
        "port": "50001",
        # "port : "50000",
        "user": "db2inst1",
        "password": "Db.Cache.12345",
        "database": "testdb",
    },
    "mssql": {
        "host": "127.0.0.1",
        "port": "14330",
        # "port": "1433",
        "user": "sa",
        "password": "Db.Cache.12345",
        "database": "master",
    },
    "mysql": {
        "host": "localhost",
        "port": "33060",
        "; port": "3306",
        "user": "root",
        "password": "Db.Cache.12345",
        "database": "dbcache",
    },
    "oracle": {
        "host": "localhost",
        "port": "15210",
        # "port": "1521",
        "user": "system",
        "password": "Db.Cache.12345",
        "database": "FREEPDB1",
    },
    "postgresql": {
        "host": "127.0.0.1",
        "port": "54320",
        # "port": "5432",
        "user": "dbcache",
        "password": "Db.Cache.12345",
        "database": "dbcache",
    },
}
