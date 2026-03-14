# db_connection.py
import pyodbc
from config import get_connection_string

def get_connection():
    """Возвращает новое подключение к базе данных."""
    try:
        conn = pyodbc.connect(get_connection_string())
        return conn
    except pyodbc.Error as e:
        print(f"Ошибка подключения к БД: {e}")
        raise