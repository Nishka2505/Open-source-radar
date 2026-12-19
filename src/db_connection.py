import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    connection = psycopg2.connect(
        host=os.getenv("RADAR_DB_HOST", "localhost"),
        port=5432,
        dbname="radar",
        user="postgres",
        password=os.getenv("DB_PASSWORD")
    )
    return connection