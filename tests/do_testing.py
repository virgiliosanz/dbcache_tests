import argparse
import concurrent
import configparser
import logging
import random
import sys
import time
from pprint import pprint

from faker import Faker
from sqlalchemy import (Column, ForeignKey, Integer, MetaData, String, Table,
                        create_engine, select)
from tqdm import tqdm


def get_engine(db_config, echo=True):
    un = db_config["user"]
    pw = db_config["password"]
    host = db_config["host"]
    port = db_config["port"]
    db = db_config["database"]
    db_type = db_config["type"]

    # print(f"{db_type}://{un}:{pw}@{host}:{port}/{db}")

    eng = None

    if "oracle" == db_type:
        # Configura tus credenciales de conexión
        cs = f"{host}:{port}/{db}"
        logging.info(f"Conecting to {cs} with {un}:{pw}")
        try:
            eng = create_engine(
                f"oracle+oracledb://:@",
                connect_args={"user": un, "password": pw, "dsn": cs},
                echo=echo,
            )

        except Exception as e:
            logging.error("Error conectando a oracle: ", e)

    elif "db2" == db_type:
        dsn = f"ibm_db_sa://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to DB2 with {dsn}")
        try:
            eng = create_engine(dsn, echo=echo)
        except Exception as e:
            logging.error("Error conectando a DB2: ", e)

    elif "mssql" == db_type:
        dsn = f"mssql+pymssql://{un}:{pw}@{host}:{port}/{db}?charset=utf8"
        # dsn = f"mssql+pymssql://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to MSSQL with {dsn}")
        try:
            eng = create_engine(dsn, echo=echo)
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a M$ SQL Server: ", e)

    elif "postgresql" == db_type:
        dsn = f"postgresql+psycopg2://{un}:{pw}@{host}:{port}/{db}"
        logging.info(f"Conecting to PostgreSQL with {dsn}")
        try:
            eng = create_engine(dsn, echo=echo)
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a PostgreSQL Server: ", e)

    elif "mysql" == db_type:
        dsn = f"mysql+pymysql://{un}:{pw}@{host}:{port}/{db}?charset=utf8mb4"
        logging.info(f"Conecting to MySQL with {dsn}")
        try:
            eng = create_engine(dsn, echo=echo)
            # print(eng)
        except Exception as e:
            logging.error("Error conectando a MySQL Server: ", e)

    return eng


metadata = MetaData()

users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(256), nullable=False),
    Column("email", String(256), nullable=False),
    Column("nickname", String(256), nullable=False),
)

posts = Table(
    "posts",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("title", String(256), nullable=False),
    Column("content", String(2048)),
)

comments = Table(
    "comments",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("post_id", Integer, ForeignKey("posts.id"), nullable=False),
    Column("content", String(2048)),
)

likes = Table(
    "likes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),
    Column("post_id", Integer, ForeignKey("posts.id"), nullable=False),
)


def insert_data(engine, num_records):
    logging.info("Inserting data...")

    faker = Faker()

    with engine.begin() as conn:
        n_users = 0

        for i in tqdm(range(num_records), desc="Users"):
            n_users += 1
            data = {
                # "user_id": n_users,
                "name": faker.name(),
                "email": faker.email(),
                "nickname": f"user_{i}",
            }

            conn.execute(users.insert().values(data))
        conn.commit()

    with engine.begin() as conn:
        n_posts = 0
        for i in tqdm(range(num_records), desc="Posts"):
            for j in range(random.randint(1, 20)):
                n_posts += 1
                data = {
                    # "post_id": n_posts,
                    "user_id": random.randint(1, n_users),
                    "title": f"title - {n_users} - {n_posts}",
                    "content": faker.text(random.randint(100, 2048)),
                }
                conn.execute(posts.insert().values(data))
        conn.commit()

    with engine.begin() as conn:
        n_likes = 0
        n_comments = 0
        for i in tqdm(range(num_records * 2), desc="Comments"):
            for k in range(random.randint(1, 20)):
                n_comments += 1
                data = {
                    # "comment_id": n_comments,
                    "user_id": random.randint(1, n_users),
                    "post_id": random.randint(1, n_posts),
                    "content": faker.text(random.randint(100, 2048)),
                }
                conn.execute(comments.insert().values(data))

            for _ in range(random.randint(1, 30)):
                n_likes += 1
                data = {
                    # "like_id": n_likes,
                    "user_id": random.randint(1, n_users),
                    "post_id": random.randint(1, n_posts),
                }
                conn.execute(likes.insert().values(data))
        conn.commit()

    return n_users, n_posts, n_likes, n_comments


def perform_queries(engine, num_queries, n_users, n_posts, n_likes, n_comments):
    # logging.info("Performing queries...")

    with engine.connect() as conn:
        for _ in tqdm(range(num_queries), desc="Queries"):
            id = random.randint(1, n_users)
            stmt = select(users).where(users.c.id == id)
            conn.execute(stmt)

            # # Query 1: Simple query
            # stmt = select(User)
            # user = session.scalars(stmt).first()
            # # print(stmt, file=f)
            # # print_row(user, f)
            #
            # # Query 2: Join query
            # stmt = select(Post).join(User.posts).filter(User.id == user.id)
            # run_stmt(session, stmt, f)
            #
            # # Query 2: Join query
            # stmt = select(Comment).join(User).join(Post).filter(User.id == user.id)
            # run_stmt(session, stmt, f)
            #
            # # Query 3: Join with filter
            # stmt = select(User).join(Post).filter(Post.title.like("Title 2%"))
            # run_stmt(session, stmt, f)
            #
            # # Query 4: Subselect
            # max_post_id = session.query(func.max(Post.id)).scalar()
            # stmt = select(Post).filter(Post.id == max_post_id)
            # run_stmt(session, stmt, f)
            #
            # # Query 5: Subselect with join
            # subquery = (
            #     session.query(
            #         Comment.post_id, func.count(Comment.id).label("comment_count")
            #     )
            #     .group_by(Comment.post_id)
            #     .subquery()
            # )
            # stmt = select(Post, subquery.c.comment_count).join(
            #     subquery, Post.id == subquery.c.post_id
            # )
            # run_stmt(session, stmt, f)


def load_config():
    # get conf
    if len(sys.argv) != 2:
        print("Pass the confie file!")
        # quit()
        conf_file = "etc/pgsql.ini"
    else:
        conf_file = sys.argv[1]
        logging.info(f"Running job at '{conf_file}'")

    # Leer archivo de configuración
    config = configparser.ConfigParser()
    config.read(conf_file)

    return config


def main():
    config = load_config()

    engine = get_engine(config["database"], False)
    if engine is None:
        logging.info("Cannot create connection")
        quit()

    parser = argparse.ArgumentParser(
        prog="ProgramName",
        description="What the program does",
        epilog="Text at the bottom of help",
    )
    parser.add_argument("-c", "--count")  # option that takes a value

    metadata.drop_all(engine)
    metadata.create_all(engine)

    num_inserts = int(config["settings"]["num_inserts"])
    num_queries = int(config["settings"]["num_queries"])

    n_users, n_posts, n_likes, n_comments = insert_data(engine, num_inserts)

    # return
    # time.sleep(2)

    paralel_jobs = int(config["settings"]["num_paralel"])
    print(f"Ejecutando {paralel_jobs} procesos en paralelo ")

    futures = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        for i in range(paralel_jobs):
            futures.append(
                executor.submit(
                    perform_queries,
                    engine,
                    num_queries,
                    n_users,
                    n_posts,
                    n_likes,
                    n_comments,
                )
            )
        for future in concurrent.futures.as_completed(futures):
            pass


if __name__ == "__main__":
    main()
