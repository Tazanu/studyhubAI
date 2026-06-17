import os
from dotenv import load_dotenv
import mysql.connector
import pandas as pd

load_dotenv()

def get_connection():
    """Create and return a MariaDB connection."""
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'studyhub_db'),
        'autocommit': True
    }
    return mysql.connector.connect(**db_config)

def query_df(sql, params=None):
    """
    Execute SQL query and return results as a pandas DataFrame.
    
    Args:
        sql: SQL query string
        params: Optional tuple of parameters for the query
    
    Returns:
        pandas.DataFrame: Query results
    """
    conn = get_connection()
    try:
        df = pd.read_sql(sql, conn, params=params)
        return df
    finally:
        conn.close()

def execute_query(sql, params=None):
    """
    Execute a SQL query (INSERT, UPDATE, DELETE) without returning results.
    
    Args:
        sql: SQL query string
        params: Optional tuple of parameters for the query
    
    Returns:
        int: Number of affected rows
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount
    finally:
        cursor.close()
        conn.close()
