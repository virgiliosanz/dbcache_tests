import oracledb

un = "system"
cs = "127.0.0.1:1521/FREEPDB1"
pw = "Db.Cache.12345"

with oracledb.connect(user=un, password=pw, dsn=cs) as connection:
    with connection.cursor() as cursor:
        sql = """select sysdate from dual"""
        for r in cursor.execute(sql):
            print(r)

        # sql = """CREATE TABLE users (id INTEGER NOT NULL, name VARCHAR2(64), email VARCHAR2(128))"""
        # print("Running SQL: \n", sql, "\n")
        # cursor.execute(sql)

        # sql = """DROP TABLE users"""
        # print("Running SQL: \n", sql, "\n")
        # cursor.execute(sql)
