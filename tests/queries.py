import random
from pprint import pprint as pp

from sqlalchemy.sql import desc, func, select, update

from shop import conf, db
from shop import tables as T

engine = db.engine("postgresql", False)

with engine.connect() as conn:
    # query = select(T.categories)
    # res = conn.execute(query)
    # ids = [x[0] for x in res]
    # print(ids)
    #
    # id = random.choice(ids)
    #
    # query = (
    #     select(
    #         T.products.c.ProductID,
    #         T.products.c.ProductName,
    #         T.categories.c.CategoryName,
    #         T.products.c.Price,
    #     )
    #     .select_from(T.products.join(T.categories))
    #     .where(T.products.c.CategoryID == id)
    # )
    # res = conn.execute(query)
    # print(query)
    # print(ids)
    # id = random.choice(ids)
    #
    # query = select(
    #     T.products.c.ProductID,
    #     T.products.c.ProductName,
    #     T.stores.c.StoreID,
    #     T.stores.c.Country,
    #     T.product_stores.c.Stock,
    # ).where(
    #     (T.product_stores.c.StoreID == T.stores.c.StoreID)
    #     & (T.product_stores.c.ProductID == T.products.c.ProductID)
    #     & (T.products.c.ProductID == id)
    # )
    # res = conn.execute(query).fetchall()
    # print(query)
    # print(res)
    #
    # products_per_page = 50
    # page = random.randint(1, int(conf.num_products / products_per_page))
    # start = page * products_per_page
    # end = start + products_per_page
    # query = (
    #     select(
    #         T.products.c.ProductID,
    #         T.products.c.ProductName,
    #         T.categories.c.CategoryName,
    #         T.products.c.Price,
    #     )
    #     .select_from(T.products.join(T.categories))
    #     .order_by(T.products.c.Price)
    #     .slice(start, end)
    # )
    # res = conn.execute(query).fetchall()
    # print(query)
    # print(res)
    # print(len(res))
    #
    # query = select(T.categories)
    # res = conn.execute(query)
    # ids = [x[0] for x in res]
    # print(ids)
    #
    # query = (
    #     select(T.orders.c.OrderID)
    #     .select_from(T.orders)
    #     .order_by(desc(T.orders.c.OrderID))
    # )
    # res = conn.execute(query).fetchone()
    #
    # print(query)
    # print("OrderID", res)
    #
    # query = (
    #     select(T.products.c.ProductID)
    #     .select_from(T.products)
    #     .order_by(desc(T.products.c.ProductID))
    # )
    # res = conn.execute(query).fetchone()
    # print(query)
    # print("ProductID", res)

    # orders = conn.execute(select(T.orders)).fetchall()
    # order_id = random.choice(orders)[0]
    # total_amount = 125.60
    # print("")
    # print(f"{order_id}: {total_amount}")
    # print("")
    #
    # query = (
    #     T.orders.update()
    #     .where(T.orders.c.OrderID == order_id)
    #     .values(TotalAmount=total_amount)
    # )
    # r = conn.execute(query).fetchall()
    # print(query)
    # pp(r)
    #
    #
    # Obtener todas las órdenes con los detalles del cliente y el total
    query = select(
        T.orders.c.OrderID,
        T.customers.c.FirstName,
        T.customers.c.LastName,
        T.orders.c.OrderDate,
        T.orders.c.TotalAmount,
    ).select_from(T.orders.join(T.customers))
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Obtener todas las revisiones de productos con el nombre del cliente y el producto
    query = select(
        T.reviews.c.ReviewID,
        T.products.c.ProductName,
        T.customers.c.FirstName,
        T.customers.c.LastName,
        T.reviews.c.Rating,
        T.reviews.c.Comment,
    ).select_from(T.reviews.join(T.products).join(T.customers))
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Obtener los productos que tienen más de 20 unidades en stock
    query = (
        select(
            T.products.c.ProductName,
            T.stores.c.Country,
            T.product_stores.c.Stock,
        )
        .select_from(T.product_stores.join(T.products).join(T.stores))
        .where(T.product_stores.c.Stock > 20)
    )
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Obtener el total de órdenes por cliente
    total_orders = func.count(T.orders.c.OrderID).label("TotalOrders")
    query = (
        select(
            T.customers.c.CustomerID,
            T.customers.c.FirstName,
            T.customers.c.LastName,
            total_orders,
        )
        .select_from(T.customers.join(T.orders))
        .group_by(
            T.customers.c.CustomerID,
            T.customers.c.FirstName,
            T.customers.c.LastName,
        )
        .having(total_orders > 0)
    )
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Obtener el total de ingresos por categoría de producto
    query = (
        select(
            T.categories.c.CategoryName,
            func.sum(T.order_details.c.Quantity * T.order_details.c.UnitPrice).label(
                "TotalIncome"
            ),
        )
        .select_from(T.order_details.join(T.products).join(T.categories))
        .group_by(T.categories.c.CategoryName)
    )
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Subselect: Obtener el producto más caro
    subquery = select(func.max(T.products.c.Price)).scalar_subquery()
    query = select(T.products.c.ProductName, T.products.c.Price).where(
        T.products.c.Price == subquery
    )
    r = conn.execute(query).fetchall()
    pp(r)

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
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    # Obtener empleados y sus entregas
    status = random.choice(conf.ship_statuses)
    query = (
        select(
            T.shipments.c.ShipmentID,
            T.shipments.c.Status,
            T.shipments.c.TrackingNumber,
            T.shipments.c.ShippedDate,
            func.count(T.order_details.c.OrderID).label("NumerOfProducts"),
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
        .where(T.shipments.c.Status == status)
    )
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)

    query = T.employees.select()
    r = conn.execute(query).fetchall()
    print(query)
    pp(r)
