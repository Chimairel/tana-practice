from fastapi import FastAPI
from database import get_conn, init_db
from routers.rides import router as rides_router
from pathlib import Path
from fastapi.responses import FileResponse

app = FastAPI(title="Mini-Tana API")

init_db()

app.include_router(rides_router)

@app.get("/", include_in_schema=False)
def serve_home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/health")
def health_check():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok;")
            result = cur.fetchone()
    return {"status": "ok", "database": "connected" if result["ok"] == 1 else "error"}