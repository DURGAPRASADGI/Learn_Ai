import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

HOST_NAME=os.getenv("localhost")
PORT=os.getenv("port")
DATABASE_NAME=os.getenv("database_name")
USER_NAME=os.getenv("user_name")
PASSWORD=os.getenv("password")

def getCon():
    return psycopg.connect(host=HOST_NAME,port=PORT,dbname=DATABASE_NAME,user=USER_NAME,password=PASSWORD)

