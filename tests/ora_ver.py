# sa-pydb.py
#
# Using SQLAlchemy 2.0 with python-oracledb
#
# https://oracle.github.io/python-oracledb/

import os

import oracledb
from sqlalchemy import create_engine, text

# Database Credentials
username = "system"
connect_string = "127.0.0.1:1521/FREEPDB1"
password = "Db.Cache.12345"

# I use Easy Connect strings like "localhost/orclpdb1".  These two lines
# let me access the components individually
cp = oracledb.ConnectParams()
cp.parse_connect_string(connect_string)

# For the default, python-oracledb Thin mode that doesn't use Oracle Instant Client
thick_mode = None

# To use python-oracledb Thick mode on macOS.
# thick_mode = {"lib_dir": os.environ.get("HOME")+"/Downloads/instantclient_23_3"}

# To use python-oracledb Thick mode on Windows
# thick_mode = {"lib_dir": r"C:\oracle\instantclient_19_15"}

# For thick mode on Linux use {} ie. no lib_dir parameter.  On Linux you
# must configure the Instant Client directory by setting LD_LIBRARY_PATH or
# running ldconfig before starting Python.
# thick_mode = {}

engine = create_engine(
    f"oracle+oracledb://{username}:{password}@{cp.host}:{cp.port}/?service_name={cp.service_name}",
    thick_mode=thick_mode,
)

with engine.connect() as connection:
    print(
        connection.scalar(
            text(
                """SELECT UNIQUE CLIENT_DRIVER FROM V$SESSION_CONNECT_INFO WHERE SID = SYS_CONTEXT('USERENV', 'SID')"""
            )
        )
    )
