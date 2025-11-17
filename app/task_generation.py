# app/task_generation.py
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from .llm_client import generate_text, DEFAULT_OPENAI_MODEL  # DEFAULT_OPENAI_MODEL optional
from .models import Task, GoalIn

# temperature mapping per mode
MODE_TEMPERATURE = {
    "conservative": 0.05,
    "balanced": 0.25,
    "creative": 0.75,
}

DEFAULT_MODEL = DEFAULT_OPENAI_MODEL  # fallback model name for OpenAI


def _build_prompt(goal: GoalIn, mode: str = "conservative") -> str:
    mode = (mode or "balanced").lower()
    if mode not in MODE_TEMPERATURE:
        mode = "balanced"

    common = f"""
You are a planning assistant.
Input goal title: {goal.title}
Description: {goal.description or ''}
Target date: {goal.target_date or ''}

Task: Break down the goal into a list of actionable tasks. For each task provide:
- id (a short label),
- title,
- description,
- depends_on (list of ids),
- duration_days (integer),
- priority (low, medium, high),
- optional assignee

Output MUST be valid JSON with this schema:
{{ "tasks": [ {{ "id":"t1","title":"...","description":"...","depends_on": [], "duration_days": 2, "priority":"high", "assignee": null }} ] }}

Keep tasks realistic and not more than 25. If no target date is provided assume 2 weeks from today.
Respond ONLY with JSON.
"""

    if mode == "conservative":
        extra = """
Be CONSERVATIVE: prefer realistic schedules, include small buffers, avoid optimistic multi-day tasks without justification.
If the target date seems tight, prefer to reduce scope or mark optional stretch tasks.
"""
    elif mode == "creative":
        extra = """
Be CREATIVE: include optional stretch goals, inventive approaches, alternative task sequences, and suggest novel workstreams.
You may propose 1-3 'creative options' as tasks with a flag in the description.
"""
    else:
        extra = """
Be BALANCED: provide practical tasks with reasonable estimates and a few optional extras if helpful.
"""

    return (common + extra + "\nRespond only with JSON.\n")


def parse_llm_json(resp_text: str) -> Dict[str, Any]:
    resp_text = (resp_text or "").strip()
    if resp_text.startswith("```") and resp_text.endswith("```"):
        inside = resp_text.strip("`\n")
        if inside.lstrip().startswith("json"):
            inside = inside.lstrip()[4:]
        resp_text = inside.strip()
    try:
        return json.loads(resp_text)
    except Exception:
        # try to extract first {...}
        start = resp_text.find("{")
        end = resp_text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(resp_text[start:end+1])
            except Exception:
                pass
    raise ValueError("Could not parse JSON from LLM response")


def generate_plan(goal: GoalIn, model: Optional[str] = None, mode: str = "conservative") -> Dict[str, Any]:
    mode = (mode or "balanced").lower()
    if mode not in MODE_TEMPERATURE:
        mode = "balanced"

    temperature = MODE_TEMPERATURE[mode]
    prompt = _build_prompt(goal, mode=mode)

    effective_model = model or DEFAULT_MODEL

    raw = generate_text(prompt, model=effective_model, temperature=temperature, max_tokens=1000)

    try:
        parsed = parse_llm_json(raw)
    except Exception as e:
        now = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        return {
            "goal": goal.dict(),
            "tasks": [
                Task(
                    id="t1",
                    title=goal.title,
                    description=goal.description or "",
                    depends_on=[],
                    duration_days=14,
                    start_date=None,
                    end_date=None,
                    assignee=None,
                    priority="high",
                ).dict()
            ],
            "generated_at": now,
            "raw_llm": raw,
            "error": str(e),
            "mode": mode,
        }

    raw_tasks = parsed.get("tasks", [])
    now = datetime.utcnow()
    schedule = {}

    def schedule_task(tid: str):
        if tid in schedule:
            return schedule[tid]
        info = next((x for x in raw_tasks if (x.get("id") or "") == tid), None)
        if info is None:
            schedule[tid] = (now, now)
            return schedule[tid]
        deps = info.get("depends_on") or []
        if not deps:
            start = now
        else:
            dep_ends = [schedule_task(d)[1] for d in deps]
            start = max(dep_ends)
        end = start + timedelta(days=int(info.get("duration_days") or 1))
        schedule[tid] = (start, end)
        return schedule[tid]

    tasks_out = []
    for idx, t in enumerate(raw_tasks):
        tid = t.get("id") or f"t{idx+1}"
        try:
            s, e = schedule_task(tid)
        except Exception:
            s, e = now, now + timedelta(days=int(t.get("duration_days") or 1))
        tasks_out.append(Task(
            id=tid,
            title=t.get("title") or "Untitled",
            description=t.get("description"),
            depends_on=t.get("depends_on") or [],
            duration_days=int(t.get("duration_days") or 1),
            start_date=s.strftime('%Y-%m-%d'),
            end_date=e.strftime('%Y-%m-%d'),
            assignee=t.get("assignee"),
            priority=t.get("priority") or "medium",
        ).dict())

    return {
        "goal": goal.dict(),
        "tasks": tasks_out,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "raw_llm": raw,
        "mode": mode,
    }
