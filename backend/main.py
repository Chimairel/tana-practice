import os
from fastapi import FastAPI, HTTPException
import psycopg
from psycopg.rows import dict_row
from pydantic import BaseModel

app = FastAPI(title="Mini-Tana API")

DATABASE_URL = os.getenv("DATABASE_URL")

def init_db():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS rides (
                    id SERIAL PRIMARY KEY,
                    rider_name TEXT NOT NULL,
                    pickup TEXT NOT NULL,
                    dropoff TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'requested'
                );
                """
            )
            cur.execute(
                """
                ALTER TABLE rides
                ADD COLUMN IF NOT EXISTS driver_name TEXT;
                """
                )
        conn.commit()

init_db()

class RideCreate(BaseModel):
    rider_name: str
    pickup: str
    dropoff: str

class RideAccept(BaseModel):
    driver_name: str


@app.get("/health")
def health_check():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            result = cur.fetchone()
    return {"status" : "ok", "database": "connected" if result[0] == 1 else "error"}


@app.post("/rides", status_code=201)
def create_ride(ride: RideCreate):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO rides (rider_name, pickup, dropoff)
                VALUES (%s, %s, %s)
                RETURNING *;
                """,
                (ride.rider_name, ride.pickup, ride.dropoff),
            )
            created_ride = cur.fetchone()
        conn.commit()
    return created_ride

@app.get("/rides")
def list_rides():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM rides ORDER BY id DESC;")
            return cur.fetchall()

@app.post("/rides/{ride_id}/accept")
def accept_ride(ride_id: int, body: RideAccept):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                
                UPDATE RIDES
                SET status = 'accepted', driver_name = %s
                WHERE id = %s AND status = 'requested'
                RETURNING *;
        
                """,
                (body.driver_name, ride_id),
            )
            updated_ride = cur.fetchone()
        conn.commit()
    if not updated_ride:
        raise HTTPException(status_code=404, detail="Ride not found or already accepted.")
    return updated_ride

@app.delete("/rides/{ride_id}")
def delete_ride(ride_id: int):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                
                DELETE FROM rides
                WHERE id = %s
                RETURNING id;

                """,
                (ride_id,),
            )
            deleted = cur.fetchone()
        conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Ride not found")
    return {"deleted_id": deleted["id"]}