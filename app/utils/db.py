# import psycopg2

# def get_db_connection():
#     return psycopg2.connect(
#         dbname="backenddb",
#         user="backend_user",
#         password="backend123",
#         host="localhost",
#         port="5432"
#     )
# app/utils/db.py
import psycopg2
from psycopg2.extras import RealDictCursor
from app.core.config import Settings

settings = Settings()

def get_db_connection():
    return psycopg2.connect(
        host=settings.DB_HOST,
        database=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        cursor_factory=RealDictCursor,
        port=settings.DB_PORT
    )



