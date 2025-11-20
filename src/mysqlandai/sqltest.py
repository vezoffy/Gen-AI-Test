from dotenv import load_dotenv
load_dotenv()

import mysql.connector
import os

print("MYSQL_HOST:", os.getenv("MYSQL_HOST"))
print("MYSQL_USER:", os.getenv("MYSQL_USER"))
print("MYSQL_PASSWORD:", os.getenv("MYSQL_PASSWORD"))
print("MYSQL_DATABASE:", os.getenv("MYSQL_DATABASE"))

try:
    conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE"),
    port=3306,
    unix_socket=None,
    use_pure=True
)

    print("Connected!")
except Exception as e:
    print("Error:", e)
