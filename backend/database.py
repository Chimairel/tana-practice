import os
import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.getenv("DATABASE_URL")

def get_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS rides (
                id SERIAL PRIMARY KEY,
                rider_name TEXT NOT NULL,
                pickup TEXT NOT NULL,
                dropoff TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'requested'
                )
                """
            )
            cur.execute(
                """
                ALTER TABLE rides
                ADD COLUMN IF NOT EXISTS driver_name TEXT
                """
            )
        conn.commit()