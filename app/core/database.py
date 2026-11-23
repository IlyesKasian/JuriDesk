import pymysql
import pymysql.cursors
from contextlib import contextmanager
from app.core.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT


# deschide conexiune Laragon
def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        cursorclass=pymysql.cursors.DictCursor
    )


# executa query select
def execute_query(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
    finally:
        conn.close()


# executa query insert, update, delete
def execute_update(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()


# context manager pentru tranzactii atomice
@contextmanager
def get_transaction():
    # facem operatiile intr-o singura tranzactie: commit daca e ok, rollback daca apare vreo eroare
    # si la final inchidem frumos conexiunea
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
