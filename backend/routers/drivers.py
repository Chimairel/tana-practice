from fastapi import APIRouter
from redis_client import get_redis
from schema import DriverPing

router = APIRouter(prefix ="/drivers", tags=["Drivers"])

DRIVERS_KEY = "drivers:online"

@router.post("/ping")

def ping_location(ping: DriverPing):
    r = get_redis()
    r.geoadd(DRIVERS_KEY, (ping.longitude, ping.latitude, ping.driver_name))
    return {
        "status": "updated",
        "driver": ping.driver_name
    }

@router.get("/nearby")

def find_nearby_drivers(latitude: float, longitude: float, radius_km: float = 5.0):
    r = get_redis()
    results = r.geosearch(
        DRIVERS_KEY,
        longitude = longitude,
        latitude = latitude,
        radius = radius_km,
        unit = "km",
        sort = "ASC",
        withdist = True,

    )
    return [
        {
            "driver_name": name,
            "distance_km": round(dist, 2)
        }
        for name, dist in results
    ]