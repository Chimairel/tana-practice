from fastapi import FastAPI
from database import get_conn, init_db
from routers.rides import router as rides_router
from pathlib import Path
from fastapi.responses import FileResponse
from redis_client import get_redis
from routers.drivers import router as drivers_router

app = FastAPI(title="Mini-Tana API")

init_db()

app.include_router(rides_router)
app.include_router(drivers_router)

@app.get("/", include_in_schema=False)
def serve_home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/health")
def health_check():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok;")
            result = cur.fetchone()
    redis_ok = get_redis().ping()
    return {
        "status": "ok",
        "database": "connected" if result["ok"] == 1 else "error",
        "redis": "connected" if redis_ok else "error"
        }