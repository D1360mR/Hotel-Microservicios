from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base


USUARIO = "root"
PASSWORD = "12345678"
HOST = "localhost"
PUERTO = "3306"
DB = "habitacionesdb"


URL_SERVIDOR = f"mysql+pymysql://{USUARIO}:{PASSWORD}@{HOST}:{PUERTO}"

engine_servidor = create_engine(URL_SERVIDOR)


with engine_servidor.connect() as conexion:
    conexion.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB}"))
    conexion.commit()

SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{USUARIO}:{PASSWORD}@{HOST}:{PUERTO}/{DB}"


engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_recycle=3600,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()