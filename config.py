import mysql.connector
from mysql.connector import Error

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='library_management',
            user='root',  # Change as per your MySQL setup
            password=''   # Change as per your MySQL setup
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None