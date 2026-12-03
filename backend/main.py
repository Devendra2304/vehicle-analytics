import os

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="Vehicle Analytics API",
    description="API for real-time vehicle crossing analytics",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_connection():
    try:
        return psycopg2.connect(
            host=os.environ["DB_HOST"],
            port=os.environ["DB_PORT"],
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=5
        )
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {error}"
        )


@app.get("/")
def root():
    return {
        "message": "Vehicle Analytics API is running"
    }


@app.get("/api/health")
def health():
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()

        return {
            "api": "online",
            "database": "connected"
        }
    finally:
        conn.close()


@app.get("/api/analytics")
def analytics():
    conn = get_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT
                    COUNT(DISTINCT (session_id, tracking_id))
                        AS total_unique_vehicles,
                    COUNT(*) FILTER (WHERE line_label = 'Up')
                        AS upward_crossings,
                    COUNT(*) FILTER (WHERE line_label = 'Down')
                        AS downward_crossings
                FROM vehicle_crossing_events
            """)

            result = cur.fetchone()
            return dict(result)

    finally:
        conn.close()


@app.get("/api/events")
def recent_events(limit: int = Query(default=20, ge=1, le=100)):
    conn = get_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT
                    event_id,
                    session_id,
                    tracking_id,
                    line_label,
                    direction,
                    event_timestamp
                FROM vehicle_crossing_events
                ORDER BY event_timestamp DESC
                LIMIT %s
            """, (limit,))

            return [dict(row) for row in cur.fetchall()]

    finally:
        conn.close()
