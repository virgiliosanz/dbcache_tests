import ibm_db_dbi
import sqlalchemy

dsn = "HOSTNAME=192.168.0.33;DATABASE=testdb;PORT=50000;UID=db2inst1;PWD=Db.Cache.12345"

conn = ibm_db_dbi.connect(dsn)
r = conn.tables("SYSCAT", "%")
# print(r)

# import ibm_db_sa

db2 = sqlalchemy.create_engine(
    "ibm_db_sa://db2inst1:Db.Cache.12345@localhost:50000/testdb"
)
print(db2)

# ibm_db_conn = ibm_db.connect("testdb", "db2inst1", "Db.Cache.12345")
#
# conn = ibm_db_dbi.Connection(ibm_db_conn)
# conn.tables("SYSCAT", "%")
#
# db2 = sqlalchemy.create_engine("ibm_db_sa://user:password@host.name.com:50000/database")
