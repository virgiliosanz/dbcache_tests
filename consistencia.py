import unittest

from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    func,
    select,
)

from shop import db


class TestGenericDatabase(unittest.TestCase):
    counter = 0  # Contador global para generar valores únicos

    @classmethod
    def setUpClass(cls):
        # Configura aquí tu motor de base de datos
        cls.engine = db.engine("pgsql", False)
        # cls.engine = db.engine("db2", True)
        # cls.engine = db.engine("mysql", True)
        cls.metadata = MetaData()

        # Definición de las tablas
        cls.users = Table(
            "users",
            cls.metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(255), nullable=False),
            Column("email", String(255), unique=True, nullable=False),
        )

        cls.products = Table(
            "products",
            cls.metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(255), nullable=False),
            Column("price", Float, nullable=False),
            Column("stock", Integer, nullable=False),
        )

        cls.orders = Table(
            "orders",
            cls.metadata,
            Column("id", Integer, primary_key=True),
            Column("user_id", Integer, ForeignKey("users.id"), nullable=False),
            Column("total", Float, nullable=False),
        )

        cls.order_details = Table(
            "order_details",
            cls.metadata,
            Column("id", Integer, primary_key=True),
            Column("order_id", Integer, ForeignKey("orders.id"), nullable=False),
            Column("product_id", Integer, ForeignKey("products.id"), nullable=False),
            Column("quantity", Integer, nullable=False),
        )

        # Crear las tablas en la base de datos
        cls.metadata.drop_all(cls.engine)
        cls.metadata.create_all(cls.engine)

    @classmethod
    def tearDownClass(cls):
        # Eliminar todas las tablas al finalizar
        cls.metadata.drop_all(cls.engine)

    def setUp(self):
        # Crear una nueva conexión y transacción para cada prueba
        self.connection = self.engine.connect()
        self.trans = self.connection.begin()

    def tearDown(self):
        # Revertir cualquier cambio después de cada prueba
        self.trans.rollback()
        self.connection.close()

    def repeat_test(self, test_function):
        for _ in range(10):
            test_function()

    def test_insert_and_query_users(self):
        def inner_test():
            # Incrementar contador global
            TestGenericDatabase.counter += 1

            # Eliminar dependencias y datos anteriores
            self.connection.execute(self.order_details.delete())
            self.connection.execute(self.orders.delete())
            self.connection.execute(self.users.delete())

            # Insertar usuarios con correos únicos
            self.connection.execute(
                self.users.insert(),
                [
                    {
                        "name": "John Doe",
                        "email": f"john.doe{TestGenericDatabase.counter}@example.com",
                    },
                    {
                        "name": "Jane Doe",
                        "email": f"jane.doe{TestGenericDatabase.counter}@example.com",
                    },
                ],
            )

            # Consultar usuarios
            sel = select(self.users).where(self.users.c.name.like("%Doe%"))
            result = self.connection.execute(sel).mappings().fetchall()

            # Validar resultados
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]["name"], "John Doe")
            self.assertEqual(result[1]["name"], "Jane Doe")

        self.repeat_test(inner_test)

    def test_advanced_queries(self):
        def inner_test():
            # Eliminar datos anteriores
            self.connection.execute(self.order_details.delete())
            self.connection.execute(self.orders.delete())
            self.connection.execute(self.products.delete())

            # Insertar productos
            self.connection.execute(
                self.products.insert(),
                [
                    {"name": "Laptop", "price": 999.99, "stock": 10},
                    {"name": "Smartphone", "price": 699.99, "stock": 20},
                ],
            )

            # Consultar productos con stock mayor a 10
            sel = select(self.products).where(self.products.c.stock > 10)
            result = self.connection.execute(sel).mappings().fetchall()

            # Validar resultados
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["name"], "Smartphone")

        self.repeat_test(inner_test)

    def test_order_summary(self):
        def inner_test():
            # Incrementar contador global
            TestGenericDatabase.counter += 1

            # Eliminar registros dependientes en orden
            self.connection.execute(self.order_details.delete())
            self.connection.execute(self.orders.delete())
            self.connection.execute(self.products.delete())
            self.connection.execute(self.users.delete())

            # Insertar usuario y productos
            user_id = self.connection.execute(
                self.users.insert().values(
                    name="Jane Doe",
                    email=f"jane.doe{TestGenericDatabase.counter}@example.com",
                )
            ).inserted_primary_key[0]

            product_id = self.connection.execute(
                self.products.insert().values(name="Smartphone", price=699.99, stock=20)
            ).inserted_primary_key[0]

            # Crear un pedido
            order_id = self.connection.execute(
                self.orders.insert().values(user_id=user_id, total=1399.98)
            ).inserted_primary_key[0]

            # Insertar detalles del pedido
            self.connection.execute(
                self.order_details.insert(),
                [{"order_id": order_id, "product_id": product_id, "quantity": 2}],
            )

            # Consultar resumen del pedido
            sel_summary = (
                select(
                    self.orders.c.id.label("order_id"),
                    self.users.c.name.label("user_name"),
                    func.sum(
                        self.products.c.price * self.order_details.c.quantity
                    ).label("total_calculated"),
                )
                .select_from(
                    self.orders.join(
                        self.users, self.orders.c.user_id == self.users.c.id
                    )
                    .join(
                        self.order_details,
                        self.orders.c.id == self.order_details.c.order_id,
                    )
                    .join(
                        self.products,
                        self.order_details.c.product_id == self.products.c.id,
                    )
                )
                .group_by(self.orders.c.id, self.users.c.name)
            )

            result_summary = self.connection.execute(sel_summary).mappings().fetchone()

            # Validar resultados
            self.assertIsNotNone(result_summary)
            self.assertEqual(result_summary["user_name"], "Jane Doe")
            self.assertAlmostEqual(
                result_summary["total_calculated"], 1399.98, places=2
            )

        self.repeat_test(inner_test)

    def test_multiple_select_queries(self):
        # Incrementar contador global
        TestGenericDatabase.counter += 1

        # Eliminar datos previos
        self.connection.execute(self.order_details.delete())
        self.connection.execute(self.orders.delete())
        self.connection.execute(self.products.delete())
        self.connection.execute(self.users.delete())

        # Insertar datos en las tablas
        self.connection.execute(
            self.users.insert(),
            [
                {
                    "name": "John Doe",
                    "email": f"john.doe{TestGenericDatabase.counter}@example.com",
                },
                {
                    "name": "Jane Doe",
                    "email": f"jane.doe{TestGenericDatabase.counter}@example.com",
                },
            ],
        )

        self.connection.execute(
            self.products.insert(),
            [
                {"name": "Laptop", "price": 999.99, "stock": 10},
                {"name": "Smartphone", "price": 699.99, "stock": 20},
                {"name": "Tablet", "price": 399.99, "stock": 15},
            ],
        )

        user_id = self.connection.execute(
            self.users.insert().values(
                name="Alice Smith",
                email=f"alice.smith{TestGenericDatabase.counter}@example.com",
            )
        ).inserted_primary_key[0]

        product_id = self.connection.execute(
            self.products.insert().values(name="Monitor", price=199.99, stock=5)
        ).inserted_primary_key[0]

        order_id = self.connection.execute(
            self.orders.insert().values(user_id=user_id, total=399.98)
        ).inserted_primary_key[0]

        self.connection.execute(
            self.order_details.insert(),
            [{"order_id": order_id, "product_id": product_id, "quantity": 2}],
        )

        def inner_test():
            # Consultas de tipo SELECT
            queries = [
                # 1. Seleccionar todos los usuarios
                select(self.users),
                # 2. Seleccionar productos con stock mayor a 10
                select(self.products).where(self.products.c.stock > 10),
                # 3. Seleccionar pedidos y sus totales
                select(self.orders.c.id, self.orders.c.total),
                # 4. Seleccionar detalles de pedidos
                select(self.order_details).where(self.order_details.c.quantity > 1),
                # 5. Seleccionar productos ordenados por precio
                select(self.products).order_by(self.products.c.price.desc()),
            ]

            # Valores esperados
            expected_results = [
                # 1. Usuarios
                [
                    {
                        "name": "John Doe",
                        "email": f"john.doe{TestGenericDatabase.counter}@example.com",
                    },
                    {
                        "name": "Jane Doe",
                        "email": f"jane.doe{TestGenericDatabase.counter}@example.com",
                    },
                    {
                        "name": "Alice Smith",
                        "email": f"alice.smith{TestGenericDatabase.counter}@example.com",
                    },
                ],
                # 2. Productos con stock mayor a 10
                [
                    {"name": "Smartphone", "price": 699.99, "stock": 20},
                    {"name": "Tablet", "price": 399.99, "stock": 15},
                ],
                # 3. Pedidos y totales
                [{"id": order_id, "total": 399.98}],
                # 4. Detalles de pedidos
                [{"order_id": order_id, "product_id": product_id, "quantity": 2}],
                # 5. Productos ordenados por precio
                [
                    {"name": "Laptop", "price": 999.99},
                    {"name": "Smartphone", "price": 699.99},
                    {"name": "Tablet", "price": 399.99},
                    {"name": "Monitor", "price": 199.99},
                ],
            ]

            # Ejecutar cada consulta y verificar resultados
            for query, expected in zip(queries, expected_results):
                result = self.connection.execute(query).mappings().fetchall()
                self.assertEqual(len(result), len(expected))
                for row, expected_row in zip(result, expected):
                    for key, value in expected_row.items():
                        self.assertEqual(row[key], value)

        self.repeat_test(inner_test)


if __name__ == "__main__":
    unittest.main()
