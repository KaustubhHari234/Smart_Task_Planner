# app/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import router
from . import db

app = FastAPI(title="Smart Task Planner", version="0.1.0")

# include API router under /api
app.include_router(router)

# simple permissive CORS for local dev; tighten for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    """
    Connect to DB (if MONGO_URI provided) during startup.
    """
    if os.getenv("MONGO_URI"):
        try:
            db.connect()
            # Optionally you can log or set up indexes here
            print("Connected to MongoDB.")
        except Exception as e:
            print("Warning: failed to connect to Mongo:", e)


@app.on_event("shutdown")
async def on_shutdown():
    """
    Close Mongo client on shutdown.
    """
    try:
        db.close()
        print("MongoDB connection closed.")
    except Exception:
        pass


@app.get("/health")
async def health():
    return {"status": "ok"}
