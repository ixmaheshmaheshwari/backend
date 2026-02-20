from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config import SQL_DB_USERNAME, SQL_DB_PASSWORD, SQL_DB_HOST, SQL_DB_PORT, DRIVER_NAME
from sqlalchemy.engine import URL
from fastapi import HTTPException

connection_url = URL.create(
    "mssql+pyodbc",
    username=SQL_DB_USERNAME,
    password=SQL_DB_PASSWORD,
    host=SQL_DB_HOST,
    port=SQL_DB_PORT,
    database="IXTAQAADMIN",
    query={"driver" : "{}".format(DRIVER_NAME), "TrustServerCertificate" : "yes"}
    )

def get_engine():
    if not hasattr(get_engine, "_engine"):
        get_engine._engine = create_engine(connection_url, echo=False, connect_args={"check_same_thread" : False}, 
                        pool_size=10, max_overflow=20, pool_timeout=60, pool_recycle=1800,)
    return get_engine._engine

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
Base = declarative_base()

def getDB():
    db = sessionLocal()
    try:
        yield db
    except Exception as error:
        print(error)
        return HTTPException(status_code=500, detail="DB Connection Failed")
    finally:
        db.close()

