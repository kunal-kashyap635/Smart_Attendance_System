# print("Database Connection code")

import mysql.connector as msq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_connection():

    try:
        
        connection = msq.connect(
            host=os.getenv("host"),
            user=os.getenv("user"),
            password=os.getenv("password"),
            database=os.getenv("database"),
            port=int(os.getenv("port"))
        )

        return connection

    except msq.Error as error:
        print("Database connection error:", error)
        return None
    
# connection = get_connection()
# print(connection)