import logging

from sqlalchemy import Engine, create_engine

from shop import conf, tables


def engine(dbconf: str, echo: bool = False) -> Engine:
    un = conf.dbs[dbconf]["user"]
    pw = conf.dbs[dbconf]["password"]
    host = conf.dbs[dbconf]["host"]
    port = conf.dbs[dbconf]["port"]
    db = conf.dbs[dbconf]["database"]

    if "oracle" == dbconf:
        # Configura tus credenciales de conexión
        cs = f"{host}:{port}/{db}"
        logging.info(f"Conecting to {cs} with {un}:{pw}")
        try:
            eng = create_engine(
                f"oracle+oracledb://:@",
                connect_args={"user": un, "password": pw, "dsn": cs},
                echo=echo,
                echo_pool=echo,
                pool_size=conf.pool_size,
                max_overflow=conf.max_overflow,
                isolation_level="AUTOCOMMIT",
            )

        except Exception as e:
            logging.error("Error conectando a oracle: ", e)

    elif "db2" == dbconf:
        dsn = f"ibm_db_sa://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to DB2 with {dsn}")
        try:
            eng = create_engine(
                dsn,
                echo=echo,
                echo_pool=echo,
                pool_size=conf.pool_size,
                max_overflow=conf.max_overflow,
                isolation_level="CURSOR STABILITY",
            )
        except Exception as e:
            logging.error("Error conectando a DB2: ", e)

    elif "mssql" == dbconf:
        dsn = f"mssql+pymssql://{un}:{pw}@{host}:{port}/{db}?charset=utf8"
        # dsn = f"mssql+pymssql://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to MSSQL with {dsn}")
        try:
            eng = create_engine(
                dsn,
                echo=echo,
                echo_pool=echo,
                pool_size=conf.pool_size,
                max_overflow=conf.max_overflow,
                isolation_level="AUTOCOMMIT",
            )
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a M$ SQL Server: ", e)

    elif "pgsql" == dbconf:
        dsn = f"postgresql+psycopg2://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to PostgreSQL with {dsn}")
        try:
            eng = create_engine(
                dsn,
                echo=echo,
                echo_pool=echo,
                pool_size=conf.pool_size,
                max_overflow=conf.max_overflow,
                isolation_level="AUTOCOMMIT",
            )
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a PostgreSQL Server: ", e)

    elif "mysql" == dbconf:
        dsn = f"mysql+pymysql://{un}:{pw}@{host}:{port}/{db}?charset=utf8mb4"
        logging.info(f"Conecting to MySQL with {dsn}")
        try:
            eng = create_engine(
                dsn,
                echo=echo,
                echo_pool=echo,
                pool_size=conf.pool_size,
                max_overflow=conf.max_overflow,
                isolation_level="AUTOCOMMIT",
            )
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a MySQL Server: ", e)

    logging.getLogger("sqlalchemy.engine.Engine").handlers.clear()

    return eng


def drop(e: Engine) -> None:
    tables.metadata.drop_all(e)


def create(e: Engine) -> None:
    tables.metadata.create_all(e)
