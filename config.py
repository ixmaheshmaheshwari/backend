import os
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

LDAP_SERVER_URL = os.environ.get("LDAP_SERVER_URL") if os.environ.get("LDAP_SERVER_URL") else "ldap://localhost:10389"
SEARCH_BASE = os.environ.get("SEARCH_BASE") if os.environ.get("SEARCH_BASE") else "ou=user,ou=system"
SQL_DB_USERNAME = os.environ.get("SQL_DB_USERNAME") if os.environ.get("SQL_DB_USERNAME") else "adminpython"
SQL_DB_PASSWORD = os.environ.get("SQL_DB_PASSWORD") if os.environ.get("SQL_DB_PASSWORD") else "AdminPython@123"
SQL_DB_HOST = os.environ.get("SQL_DB_HOST") if os.environ.get("SQL_DB_HOST") else "taqa.innovatechs.com"
SQL_DB_NAME = os.environ.get("SQL_DB_NAME") if os.environ.get("SQL_DB_NAME") else "IXTAQAADMIN"
SQL_DB_PORT = os.environ.get("SQL_DB_PORT") if os.environ.get("SQL_DB_PORT") else "1433"
DRIVER_NAME = os.environ.get("DRIVER_NAME") if os.environ.get("DRIVER_NAME") else "ODBC Driver 17 for SQL Server"
UPLOAD_FOLDER = "../taqa_attachments"
LOGGING_CHANNEL = "LOGGING_CHANNEL"
SECRET_KEY = "taqainnovatechs"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440
REDIS_SERVER='localhost'
REDIS_PORT=6379