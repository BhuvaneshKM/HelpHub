import psycopg2
import os


def get_connection():

    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        conn = psycopg2.connect(database_url)

    elif os.environ.get("VERCEL") == "1":
        raise RuntimeError("Set DATABASE_URL in the Vercel project environment.")

    else:
        conn = psycopg2.connect(
            host="localhost",
            database="helphub",
            user="postgres",
            password="1234"
        )

    return conn