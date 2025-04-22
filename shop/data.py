#!/usr/bin/env python3

import random

import faker_commerce
import redis
from faker import Faker
from sqlalchemy import Engine
from tqdm import tqdm
from ulid import ULID

from shop import conf, tables


def reset_redis() -> None:
    with redis.Redis(host=conf.redis["host"], port=conf.redis["port"], db=0) as r:
        r.flushall()
        r.flushdb()


def load_data(engine: Engine) -> None:
    fake = Faker()
    fake.add_provider(faker_commerce.Provider)
    with engine.connect() as conn:
        stores = []
        for _ in tqdm(range(conf.num_stores), "Stores"):
            id = str(ULID())
            stores.append(id)
            conn.execute(
                tables.stores.insert(),
                {
                    "StoreID": id,
                    "Country": fake.country(),
                },
            )
            conn.commit()

        for _ in tqdm(range(conf.num_customers), desc="Customers"):
            conn.execute(
                tables.customers.insert(),
                {
                    "CustomerID": str(ULID()),
                    "FirstName": fake.first_name(),
                    "LastName": fake.last_name(),
                    "Email": fake.email(),
                    "Phone": fake.phone_number(),
                    "Address": fake.address(),
                    "City": fake.city(),
                    "State": fake.state(),
                    "ZipCode": fake.zipcode(),
                    "Country": fake.country(),
                    "StoreID": random.choice(stores),
                },
            )
            conn.commit()

        categories = []
        for _ in tqdm(range(conf.num_categories), desc="Categories"):
            category = fake.ecommerce_category()

            id = str(ULID())
            categories.append(id)
            conn.execute(
                tables.categories.insert(),
                {
                    "CategoryID": id,
                    "CategoryName": category,
                    "Description": category,
                },
            )
            conn.commit()

        suppliers = []
        for _ in tqdm(range(conf.num_suppliers), desc="Suppliers"):
            id = str(ULID())
            suppliers.append(id)
            conn.execute(
                tables.suppliers.insert(),
                {
                    "SupplierID": id,
                    "SupplierName": fake.company(),
                    "ContactName": fake.name(),
                    "ContactEmail": fake.email(),
                    "ContactPhone": fake.phone_number(),
                    "Address": fake.address(),
                    "City": fake.city(),
                    "State": fake.state(),
                    "ZipCode": fake.zipcode(),
                    "Country": fake.country(),
                },
            )
            conn.commit()

        for _ in tqdm(range(conf.num_employees), desc="Employees"):
            conn.execute(
                tables.employees.insert(),
                {
                    "EmployeeID": str(ULID()),
                    "FirstName": fake.first_name(),
                    "LastName": fake.last_name(),
                    "Email": fake.email(),
                    "Phone": fake.phone_number(),
                },
            )
            conn.commit()

        for _ in tqdm(range(conf.num_products), desc="Products"):
            product_id = str(ULID())
            conn.execute(
                tables.products.insert(),
                {
                    "ProductID": product_id,
                    "CategoryID": random.choice(categories),
                    "ProductName": fake.ecommerce_name(),
                    "Price": fake.pyfloat(left_digits=2, right_digits=2, positive=True),
                    "Description": fake.text(50),
                },
            )
            conn.commit()

            for _ in range(fake.pyint(max_value=conf.max_suppliers_per_product)):
                conn.execute(
                    tables.product_suppliers.insert(),
                    {
                        "ProductID": product_id,
                        "SupplierID": random.choice(suppliers),
                    },
                )
                conn.commit()

            for _ in range(fake.pyint(max_value=conf.max_stores_per_product)):
                conn.execute(
                    tables.product_stores.insert(),
                    {
                        "StoreID": random.choice(stores),
                        "ProductID": product_id,
                        "Stock": fake.pyint(conf.max_stock),
                    },
                )
                conn.commit()
