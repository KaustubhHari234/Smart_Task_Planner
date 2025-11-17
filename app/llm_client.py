# app/llm_client.py
"""
OpenAI LLM client wrapper.

Uses the OpenAI Python library (modern client). Falls back to an offline stub
if OPENAI_API_KEY is missing and OFFLINE_FALLBACK is enabled.

See OpenAI Chat Completions docs for usage details.
"""
import os
import json
from typing import Optional, Dict, Any

# Use the modern OpenAI client (the library 'openai' on PyPI).
try:
    from openai import OpenAI
    _HAS_OPENAI = True
except Exception:
    _HAS_OPENAI = False

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# Default chat model - change via env if you prefer (e.g. "gpt-4o", "gpt-4o-mini", etc.)
DEFAULT_OPENAI_MODEL = os.getenv("DEFAULT_OPENAI_MODEL", "gpt-3.5-turbo")
OFFLINE_FALLBACK = os.getenv("OFFLINE_FALLBACK", "false").lower() in ("1", "true", "yes")


def _offline_stub_response() -> str:
    return """
{
  "tasks": [
    {"id":"t1","title":"Define scope","description":"Write clear scope and acceptance criteria","depends_on":[],"duration_days":2,"priority":"high","assignee":null},
    {"id":"t2","title":"Design mockups","description":"Create simple UI wireframes","depends_on":["t1"],"duration_days":2,"priority":"medium","assignee":null},
    {"id":"t3","title":"Implement MVP","description":"Build minimal functionality","depends_on":["t2"],"duration_days":5,"priority":"high","assignee":null}
  ]
}
"""


def _sanitize_error(e: Exception) -> str:
    # Keep message short and non-sensitive
    return str(e).replace(os.getenv("OPENAI_API_KEY", ""), "[REDACTED]")


def generate_text(prompt: str,
                  model: Optional[str] = None,
                  temperature: float = 0.2,
                  max_tokens: int = 1000,
                  timeout: int = 60,
                  ) -> str:
    """
    Generate text using OpenAI chat completions.
    - `prompt` is a single textual prompt (we put it into a user message).
    - if `model` is None, DEFAULT_OPENAI_MODEL is used.
    - returns the assistant text (string).
    """
    use_model = (model or DEFAULT_OPENAI_MODEL).strip()
    if use_model.lower() in ("none", "null", ""):
        use_model = DEFAULT_OPENAI_MODEL

    # If no key and offline fallback enabled, return stub
    if not OPENAI_API_KEY:
        if OFFLINE_FALLBACK:
            return _offline_stub_response()
        raise RuntimeError("OPENAI_API_KEY not set; set it or enable OFFLINE_FALLBACK for local dev.")

    # Use the OpenAI Python client if available
    if _HAS_OPENAI:
        try:
            client = OpenAI(api_key=OPENAI_API_KEY)
            # Create a chat completion call with a single user message containing the prompt.
            # We do minimal wrapping here; the prompt from task_generation asks for JSON.
            response = client.chat.completions.create(
                model=use_model,
                messages=[
                    {"role": "system", "content": "You are a planning assistant that must respond with valid JSON when asked."},
                    {"role": "user", "content": prompt},
                ],
                temperature=float(temperature),
                max_tokens=int(max_tokens),
            )
            # Response shape may vary; try to get assistant content
            try:
                # new client returns choices list; message may be in choices[0].message.content
                choices = getattr(response, "choices", None) or response.get("choices", None)  # fallback dict-like
                if choices and len(choices) > 0:
                    first = choices[0]
                    # handle different shapes
                    content = None
                    if hasattr(first, "message") and isinstance(first.message, dict):
                        content = first.message.get("content")
                    elif isinstance(first, dict) and "message" in first:
                        content = first["message"].get("content")
                    elif "text" in first:
                        content = first.get("text")
                    if content:
                        return content
                # Fallback: try response string
                return json.dumps(response, default=str)
            except Exception:
                return str(response)
        except Exception as e:
            # fall through to REST fallback if client library fails, or raise sanitized error
            msg = _sanitize_error(e)
            # try REST fallback below
    # If library not available or SDK failed, call REST directly
    import requests
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": use_model,
        "messages": [
            {"role": "system", "content": "You are a planning assistant that must respond with valid JSON when asked."},
            {"role": "user", "content": prompt},
        ],
        "temperature": float(temperature),
        "max_tokens": int(max_tokens),
    }
    try:
        resp = requests.post(url, headers=headers, json=body, timeout=timeout)
        # Raise for non-2xx
        resp.raise_for_status()
    except requests.HTTPError as he:
        # sanitize
        txt = resp.text if resp is not None else ""
        snippet = txt[:300] if txt else ""
        raise RuntimeError(f"OpenAI API HTTP error: {resp.status_code if resp is not None else 'unknown'}. Response snippet: {snippet}")
    except Exception as e:
        raise RuntimeError(f"OpenAI request failed: {_sanitize_error(e)}")

    data = resp.json()
    # extract assistant text
    try:
        choices = data.get("choices", [])
        if choices and len(choices) > 0:
            c = choices[0]
            # chat completions typically have message.content
            msg = c.get("message", {}).get("content") or c.get("text")
            if msg:
                return msg
    except Exception:
        pass
    return json.dumps(data)
