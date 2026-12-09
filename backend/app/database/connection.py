
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Read database settings from environment variables.
# Defaults preserve the existing local Windows connection.
server = os.getenv("DB_SERVER", "localhost")
database = os.getenv("DB_DATABASE", "VideoPlatformDB")
driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# Use Windows Authentication locally, or SQL Authentication in Docker.
if os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() == "yes":
    connection_string += "Trusted_Connection=yes;"
else:
    username = os.getenv("DB_USERNAME")
    password = os.getenv("DB_PASSWORD")

    connection_string += f"UID={username};PWD={password};"

connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)

engine = create_engine(
    connection_url,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

class Base(DeclarativeBase):
    pass