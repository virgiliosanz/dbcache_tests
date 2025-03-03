# import pymssql
# from sqlalchemy import create_engine
#
dsn = "mssql+pymssql://sa:Db.Cache.12345@127.0.0.1:1433/master?charset=utf8"
#
# mssql = create_engine(dsn)
# print(mssql)
#
# conn = mssql.connect()
# print(conn)
#
#
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Configuración de la base de datos
engine = create_engine(dsn)

# Configuración del modelo de usuario
Base = declarative_base()


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nombre = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)


# Crear la tabla 'usuarios'
Base.metadata.create_all(engine)

# Insertar usuarios de ejemplo
from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)
session = Session()

usuarios_demo = [
    {"nombre": "Alice", "email": "alice@example.com"},
    {"nombre": "Bob", "email": "bob@example.com"},
]

for usuario in usuarios_demo:
    new_usuario = Usuario(nombre=usuario["nombre"], email=usuario["email"])
    session.add(new_usuario)

session.commit()

# Seleccionar y mostrar todos los usuarios
usuarios = session.query(Usuario).all()
print("Todos los usuarios:")
for usuario in usuarios:
    print(f"{usuario.id}: {usuario.nombre} ({usuario.email})")

# Borrar la tabla 'usuarios'
Base.metadata.drop_all(engine)
