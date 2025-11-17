# app/routes.py
import os
import asyncio
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from .models import GoalIn
from .task_generation import generate_plan
from . import db
from .utils import iso_now

router = APIRouter()


@router.post("/generate", summary="Generate task plan from goal")
async def generate(goal: GoalIn,
                   save: Optional[bool] = Query(False),
                   model: Optional[str] = Query(None),
                   mode: Optional[str] = Query("conservative")):
    """
    - mode: 'conservative' | 'balanced' | 'creative'
    """
    mode = (mode or "conservative").lower()
    if mode not in ("conservative", "balanced", "creative"):
        raise HTTPException(status_code=400, detail="mode must be one of: conservative, balanced, creative")

    try:
        # run CPU/IO bound generate_plan in thread
        if model:
            plan = await asyncio.to_thread(generate_plan, goal, model, mode)
        else:
            plan = await asyncio.to_thread(generate_plan, goal, None, mode)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Plan generation failed: {exc}")

    plan_meta = {
        "goal": plan.get("goal"),
        "generated_at": plan.get("generated_at") or iso_now(),
        "tasks": plan.get("tasks"),
        "raw_llm": plan.get("raw_llm", None),
        "mode": plan.get("mode", mode),
    }

    if save and os.getenv("MONGO_URI"):
        try:
            inserted_id = await db.save_plan(plan_meta)
            plan_meta["id"] = inserted_id
        except Exception as e:
            plan_meta["db_error"] = str(e)

    return JSONResponse(content=plan_meta)


@router.get("/plans/{plan_id}", summary="Get saved plan by id")
async def get_plan(plan_id: str):
    if not os.getenv("MONGO_URI"):
        raise HTTPException(status_code=400, detail="MONGO_URI not configured")
    try:
        found = await db.get_plan(plan_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    if not found:
        raise HTTPException(status_code=404, detail="Plan not found")
    found["_id"] = str(found.get("_id"))
    return found


@router.get("/plans", summary="List recent saved plans")
async def list_plans(limit: int = 20):
    if not os.getenv("MONGO_URI"):
        raise HTTPException(status_code=400, detail="MONGO_URI not configured")
    try:
        rows = await db.list_plans(limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"count": len(rows), "plans": rows}
