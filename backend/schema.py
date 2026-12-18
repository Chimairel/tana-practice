from pydantic import BaseModel

class RideCreate(BaseModel):
    rider_name: str
    pickup: str
    dropoff: str

class RideAccept(BaseModel):
    driver_name: str

class DriverPing(BaseModel):
    driver_name: str
    latitude: float
    longitude: float
    