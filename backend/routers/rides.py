from fastapi import APIRouter, HTTPException
from database import get_conn
from schema import RideCreate, RideAccept

router = APIRouter(prefix="/rides", tags=["Rides"])


@router.post("", status_code=201)
def create_ride(ride: RideCreate):
    with get_conn() as conn:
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


@router.get("")
def list_rides():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM rides ORDER BY id DESC;")
            return cur.fetchall()


@router.post("/{ride_id}/accept")
def accept_ride(ride_id: int, body: RideAccept):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE rides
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


@router.delete("/{ride_id}")
def delete_ride(ride_id: int):
    with get_conn() as conn:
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
        raise HTTPException(status_code=404, detail="Ride not found.")
    return {"deleted_id": deleted["id"]}