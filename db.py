import mysql.connector
from mysql.connector import Error
import os

def connect_db():
    """
    Connects to the MySQL database.
    Retries or handles errors gracefully.
    """
    try:
        # Configuration - simplified for this environment
        # In a real app, use environment variables
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""), # Default empty password for local root
            database="sales_inventory_db"
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None
