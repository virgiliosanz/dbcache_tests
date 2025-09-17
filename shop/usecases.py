#!/usr/bin/env python3

import logging
import random
import time
from datetime import date

from faker import Faker
from sqlalchemy import Engine
from sqlalchemy.sql import func, select
from ulid import ULID

from shop import conf
from shop import tables as T


def navigate(engine: Engine, duration: int) -> None:
    navigations = 0
    queries = 0
    with engine.connect() as conn:
        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.navigating_max_seconds_in_page)
                time.sleep(s)

                # Rellenaría el selector para el filtro
                query = select(T.categories)
                conn.execute(query).fetchall()
                queries = queries + 1

                # Choose listing by product or a page on the complete list
                query = _query_random_products()
                logging.warning(query)
                products = conn.execute(query)
                queries = queries + 1
                if products.rowcount > 0:
                    products = products.fetchall()
                else:
                    continue

                # read some random products
                for _ in range(conf.navigating_max_products_seen):
                    # Leemos producto
                    product_id = random.choice(products)._mapping[
                        T.products.c.ProductID
                    ]
                    query = T.products.select().where(
                        T.products.c.ProductID == product_id
                    )
                    conn.execute(query).fetchone()
                    queries = queries + 1

                    # leemos reviews
                    query = (
                        T.reviews.select()
                        .where(T.reviews.c.ProductID == product_id)
                        .order_by(T.reviews.c.ReviewID.desc())
                        .limit(conf.review_max_reviews_per_product)
                    )
                    conn.execute(query).fetchone()
                    queries = queries + 1

                    # Leemos stock
                    query = select(
                        T.products.c.ProductID,
                        T.products.c.ProductName,
                        T.stores.c.StoreID,
                        T.stores.c.Country,
                        T.product_stores.c.Stock,
                    ).where(
                        (T.product_stores.c.StoreID == T.stores.c.StoreID)
                        & (T.product_stores.c.ProductID == T.products.c.ProductID)
                        & (T.products.c.ProductID == product_id)
                    )

                    conn.execute(query).fetchall()
                    queries = queries + 1

                navigations = navigations + 1
                # _monitor(duration, f"navigations: {navigations} queries: {queries}")

            except Exception as err:
                logging.exception(err)
    _monitor(duration, f"navigations: {navigations} queries: {queries}")


def buy(engine: Engine, duration: int) -> None:
    buys = 0
    queries = 0
    with engine.connect() as conn:
        customers = conn.execute(
            select(T.customers.c.CustomerID).select_from(T.customers)
        ).fetchall()
        queries = queries + 1
        stores = conn.execute(
            select(T.stores.c.StoreID).select_from(T.stores)
        ).fetchall()
        queries = queries + 1

        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.buying_max_seconds_between)
                time.sleep(s)

                query = _query_random_products()
                logging.warning(query)
                products = conn.execute(query).fetchall()
                queries = queries + 1

                # Creamos la orden
                order_id = str(ULID())
                customer_id = random.choice(customers)._mapping[
                    T.customers.c.CustomerID
                ]
                store_id = random.choice(stores)._mapping[T.stores.c.StoreID]
                total_amount = 0
                conn.execute(
                    T.orders.insert(),
                    {
                        "OrderID": order_id,
                        "CustomerID": customer_id,
                        "StoreID": store_id,
                        "OrderData": date.today(),
                        "TotalAmmount": total_amount,
                    },
                )
                conn.commit()
                queries = queries + 1

                # ver cuantos articulos vamos a añadir a la compra
                for _ in range(random.randint(1, conf.buying_max_products_per_sell)):
                    product = random.choice(products)
                    product_id = product._mapping[T.products.c.ProductID]
                    product_price = product._mapping[T.products.c.Price]
                    quantity = random.randint(1, conf.buying_max_per_product)

                    # añadimos los detalles del articulo a la compra
                    conn.execute(
                        T.order_details.insert(),
                        {
                            "OrderID": order_id,
                            "ProductID": product_id,
                            "Quantity": quantity,
                            "UnitPrice": product_price,
                        },
                    )
                    conn.commit()
                    total_amount = total_amount + (quantity * product_price)
                    queries = queries + 1

                    # Actualizamos el stock en la tienda
                    query = (
                        T.product_stores.update()
                        .where(
                            (T.product_stores.c.StoreID == store_id)
                            & (T.product_stores.c.ProductID == product_id)
                        )
                        .values(Stock=(T.product_stores.c.Stock - quantity))
                    )
                    conn.execute(query)
                    conn.commit()
                    queries = queries + 1

                # Actualizamos el precio total en la compra
                query = (
                    T.orders.update()
                    .where(T.orders.c.OrderID == order_id)
                    .values(TotalAmount=total_amount)
                )
                conn.execute(query)
                conn.commit()
                queries = queries + 1

                buys = buys + 1
                # _monitor(duration, f"buys: {buys} queries: {queries}")
            except Exception as err:
                logging.exception(err)

    _monitor(duration, f"buys: {buys} queries: {queries}")


def review(engine: Engine, duration: int) -> None:
    fake = Faker()
    reviews = 0
    queries = 0
    with engine.connect() as conn:
        customers = conn.execute(
            select(T.customers.c.CustomerID).select_from(T.customers)
        ).fetchall()
        queries = queries + 1
        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.review_max_seconds_between)
                time.sleep(s)

                query = _query_random_products()
                products = conn.execute(query).fetchall()
                queries = queries + 1
                logging.info("doing results: %d query: %s", len(products), query)
                customer_id = random.choice(customers)._mapping[
                    T.customers.c.CustomerID
                ]

                for _ in range(random.randint(1, conf.review_max_products)):
                    product_id = random.choice(products)[0]
                    logging.info(
                        "customer %s reviewing product: %s", customer_id, product_id
                    )
                    conn.execute(
                        T.reviews.insert(),
                        {
                            "ReviewID": str(ULID()),
                            "ProductID": product_id,
                            "CustomerID": customer_id,
                            "Rating": random.randint(1, 5),
                            "ReviewDate": date.today(),
                            "Comment": fake.text(conf.review_max_comment_size),
                        },
                    )
                    conn.commit()
                    queries = queries + 1
                reviews = reviews + 1
                # _monitor(duration, f"reviews: {reviews} queries: {queries}")
            except Exception as err:
                logging.exception(err)

    _monitor(duration, f"reviews: {reviews} queries: {queries}")


def ship(engine: Engine, duration: int) -> None:
    ships = 0
    queries = 0
    with engine.connect() as conn:
        employees = conn.execute(T.employees.select()).fetchall()
        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.shipping_max_seconds_between)
                time.sleep(s)
                query = T.orders.select().where(T.orders.c.Status == None)
                res = conn.execute(query)
                queries = queries + 1

                if not res.returns_rows:
                    conn.rollback()
                    continue

                orders = res.fetchall()
                for order in orders:
                    order_id = order._mapping[T.orders.c.OrderID]
                    query = (
                        T.orders.update()
                        .values(Status="shipped")
                        .where(T.orders.c.OrderID == order_id)
                    )
                    conn.execute(query)
                    conn.commit()
                    queries = queries + 1

                    employee_id = random.choice(employees)[0]
                    query = conn.execute(
                        T.shipments.insert(),
                        {
                            "ShipmentID": str(ULID()),
                            "OrderID": order_id,
                            "EmployeeID": employee_id,
                            "ShippedDate": date.today(),
                            "DeliveryDate": date.today(),
                            "Status": random.choice(conf.ship_statuses),
                            "TrackingNumber": str(ULID()),
                        },
                    )
                    conn.commit()
                    queries = queries + 1

                ships = ships + 1
                # _monitor(duration, f"ships: {ships} queries: {queries}")

            except Exception as err:
                logging.exception(err)
    _monitor(duration, f"ships: {ships} queries: {queries}")


def restock(engine: Engine, duration: int) -> None:
    restocks = 0
    queries = 0
    with engine.connect() as conn:
        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.restocking_max_seconds_betwen)
                time.sleep(s)
                query = T.product_stores.select().where(
                    T.product_stores.c.Stock < conf.restocking_min_products_per_store
                )
                stocks = conn.execute(query).fetchall()
                queries = queries + 1
                for stock in stocks:
                    query = (
                        T.product_stores.update()
                        .values(Stock=conf.restocking_min_products_per_store)
                        .where(
                            (
                                T.product_stores.c.StoreID
                                == stock._mapping[T.product_stores.c.StoreID]
                            )
                            & (
                                T.product_stores.c.ProductID
                                == stock._mapping[T.product_stores.c.ProductID]
                            )
                        )
                    )
                    conn.execute(query)
                    conn.commit()
                    queries = queries + 1

                restocks = restocks + 1
                # _monitor(duration, f"restocks: {restocks} queries: {queries}")
            except Exception as err:
                logging.exception(err)

    _monitor(duration, f"restocks: {restocks} queries: {queries}")


def marketing(engine: Engine, duration: int) -> None:
    reports = 0
    queries = 0
    with engine.connect() as conn:
        t_end = time.time() + duration * 60
        while time.time() < t_end:
            try:
                s = random.uniform(0, conf.marketing_max_seconds_betwen)
                time.sleep(s)

                # Obtener las ultimas órdenes con los detalles del cliente y el total
                query = (
                    select(
                        T.orders.c.OrderID,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                        T.orders.c.OrderDate,
                        T.orders.c.TotalAmount,
                    )
                    .select_from(T.orders.join(T.customers))
                    .order_by(T.orders.c.OrderID.desc())
                    .limit(conf.marketing_max_row_per_report)
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Obtener las últimas revisiones de productos con el nombre del cliente y el producto
                query = (
                    select(
                        T.reviews.c.ReviewID,
                        T.products.c.ProductName,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                        T.reviews.c.Rating,
                        T.reviews.c.Comment,
                    )
                    .select_from(T.reviews.join(T.products).join(T.customers))
                    .order_by(T.reviews.c.ReviewID.desc())
                    .limit(conf.marketing_max_row_per_report)
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Obtener los productos que tienen más de 'restocking_min_products_per_store' unidades en stock
                query = (
                    select(
                        T.products.c.ProductName,
                        T.stores.c.Country,
                        T.product_stores.c.Stock,
                    )
                    .select_from(T.product_stores.join(T.products).join(T.stores))
                    .where(
                        T.product_stores.c.Stock
                        < conf.restocking_min_products_per_store
                    )
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Obtener el report de los que tienen mayor número de órdenes por cliente
                total_orders = func.count(T.orders.c.OrderID).label("TotalOrders")
                query = (
                    select(
                        T.customers.c.CustomerID,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                        total_orders,
                    )
                    .select_from(T.customers.outerjoin(T.orders))
                    .group_by(
                        T.customers.c.CustomerID,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                    )
                    .having(total_orders > 0)
                    .order_by(total_orders.desc())
                    .limit(conf.marketing_max_row_per_report)
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Obtener el total de ingresos por categoría de producto
                query = (
                    select(
                        T.categories.c.CategoryName,
                        func.sum(
                            T.order_details.c.Quantity * T.order_details.c.UnitPrice
                        ).label("TotalIncome"),
                    )
                    .select_from(T.order_details.join(T.products).join(T.categories))
                    .group_by(T.categories.c.CategoryName)
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Subselect: Obtener el producto más caro
                subquery = select(func.max(T.products.c.Price)).scalar_subquery()
                query = select(T.products.c.ProductName, T.products.c.Price).where(
                    T.products.c.Price == subquery
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Subselect: Obtener el cliente que más ha gastado en total
                query = (
                    select(
                        T.customers.c.CustomerID,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                        func.sum(T.orders.c.TotalAmount).label("TotalSpent"),
                    )
                    .select_from(T.customers.join(T.orders))
                    .group_by(
                        T.customers.c.CustomerID,
                        T.customers.c.FirstName,
                        T.customers.c.LastName,
                    )
                    .order_by(func.sum(T.orders.c.TotalAmount).desc())
                    .limit(1)
                )
                conn.execute(query).fetchall()
                queries = queries + 1

                # Obtener empleados y sus entregas
                status = random.choice(conf.ship_statuses)
                num_products = func.count(T.order_details.c.OrderID).label(
                    "NumerOfProducts"
                )
                query = (
                    select(
                        T.shipments.c.ShipmentID,
                        T.shipments.c.Status,
                        T.shipments.c.TrackingNumber,
                        T.shipments.c.ShippedDate,
                        num_products,
                        T.orders.c.TotalAmount,
                        T.customers.c.CustomerID,
                        T.employees.c.FirstName,
                        T.employees.c.Email,
                    )
                    .select_from(
                        T.shipments.join(T.orders)
                        .join(T.order_details)
                        .join(T.customers)
                        .join(T.employees)
                    )
                    .group_by(T.shipments.c.ShipmentID)
                    .group_by(T.orders.c.TotalAmount)
                    .group_by(T.customers.c.CustomerID)
                    .group_by(T.employees.c.Email)
                    .group_by(T.employees.c.FirstName)
                    .group_by(T.shipments.c.Status)
                    .group_by(T.shipments.c.TrackingNumber)
                    .group_by(T.shipments.c.ShippedDate)
                    .where(T.shipments.c.Status == status)
                    .order_by(num_products.desc())
                    .limit(conf.marketing_max_row_per_report)
                )
                conn.execute(query).fetchall()
                queries = queries + 1
                reports = reports + 1

                # _monitor(duration, f"marketing reports: {reports} queries: {queries}")

            except Exception as err:
                logging.exception(err)

    _monitor(duration, f"marketing reports: {reports} queries: {queries}")


def _monitor(duration, msg):
    t_end = time.time() + duration * 60
    left = time.strftime("%H:%M:%S", time.gmtime(t_end - time.time()))
    txt = f"{left}: {msg}"
    print(txt)

    # LINE_FLUSH = "\r\033[K"
    # UP_FRONT_LINE = "\033[F"
    # print(UP_FRONT_LINE + LINE_FLUSH + txt)


def _query_random_products() -> select:
    pages = int(conf.num_products / conf.navigating_products_per_page) - 1
    page = random.randint(0, pages)

    start = page * conf.navigating_products_per_page
    end = start + conf.navigating_products_per_page
    query = (
        select(
            T.products.c.ProductID,
            T.products.c.ProductName,
            T.categories.c.CategoryName,
            T.products.c.Price,
        )
        .select_from(T.products.join(T.categories))
        .slice(start, end)
    )

    select_order = random.randint(0, 3)
    if select_order == 0:
        query.order_by(T.products.c.Price)
    elif select_order == 1:
        query.order_by(T.categories.c.CategoryName)
    elif select_order == 2:
        query.order_by(T.products.c.ProductName)

    return query
