#!/usr/bin/env python3

from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
)

metadata = MetaData()

stores = Table(
    "Stores",
    metadata,
    Column("StoreID", String(26), primary_key=True),
    Column("Country", String(255)),
)

customers = Table(
    "Customers",
    metadata,
    Column("CustomerID", String(26), primary_key=True),
    Column("FirstName", String(50)),
    Column("LastName", String(50)),
    Column("Email", String(255)),
    Column("Phone", String(40)),
    Column("Address", String(255)),
    Column("City", String(255)),
    Column("State", String(255)),
    Column("ZipCode", String(10)),
    Column("Country", String(255)),
    Column("StoreID", String(26), ForeignKey("Stores.StoreID")),
)

categories = Table(
    "Categories",
    metadata,
    Column("CategoryID", String(26), primary_key=True),
    Column("CategoryName", String(255)),
    Column("Description", Text),
)

products = Table(
    "Products",
    metadata,
    Column("ProductID", String(26), primary_key=True),
    Column("CategoryID", String(26), ForeignKey("Categories.CategoryID")),
    Column("ProductName", String(255)),
    Column("Price", Numeric),
    Column("Description", Text),
)

product_stores = Table(
    "ProductsStore",
    metadata,
    Column("StoreID", String(26), ForeignKey("Stores.StoreID")),
    Column("ProductID", String(26), ForeignKey("Products.ProductID")),
    Column("Stock", Integer),
)

orders = Table(
    "Orders",
    metadata,
    Column("OrderID", String(26), primary_key=True),
    Column("CustomerID", String(26), ForeignKey("Customers.CustomerID")),
    Column("StoreID", String(26), ForeignKey("Stores.StoreID")),
    Column("OrderDate", Date),
    Column("Status", String(50)),
    Column("TotalAmount", Numeric),
)

order_details = Table(
    "OrderDetails",
    metadata,
    Column("OrderID", String(26), ForeignKey("Orders.OrderID")),
    Column("ProductID", String(26), ForeignKey("Products.ProductID")),
    Column("Quantity", Integer),
    Column("UnitPrice", Numeric),
)

suppliers = Table(
    "Suppliers",
    metadata,
    Column("SupplierID", String(26), primary_key=True),
    Column("SupplierName", String(255)),
    Column("ContactName", String(50)),
    Column("ContactEmail", String(255)),
    Column("ContactPhone", String(40)),
    Column("Address", String(255)),
    Column("City", String(50)),
    Column("State", String(50)),
    Column("ZipCode", String(10)),
    Column("Country", String(255)),
)

product_suppliers = Table(
    "ProductSuppliers",
    metadata,
    Column("ProductID", String(26), ForeignKey("Products.ProductID")),
    Column("SupplierID", String(26), ForeignKey("Suppliers.SupplierID")),
)

reviews = Table(
    "Reviews",
    metadata,
    Column("ReviewID", String(26), primary_key=True),
    Column("ProductID", String(26), ForeignKey("Products.ProductID")),
    Column("CustomerID", String(26), ForeignKey("Customers.CustomerID")),
    Column("Rating", Integer),
    Column("Comment", Text),
    Column("ReviewDate", Date),
)

employees = Table(
    "Employees",
    metadata,
    Column("EmployeeID", String(26), primary_key=True),
    Column("FirstName", String(50)),
    Column("LastName", String(50)),
    Column("Email", String(255)),
    Column("Phone", String(40)),
)

shipments = Table(
    "Shipments",
    metadata,
    Column("ShipmentID", String(26), primary_key=True),
    Column("OrderID", String(26), ForeignKey("Orders.OrderID")),
    Column("EmployeeID", String(26), ForeignKey("Employees.EmployeeID")),
    Column("ShippedDate", Date),
    Column("DeliveryDate", Date),
    Column("Status", String(50)),
    Column("TrackingNumber", String(26)),
)
