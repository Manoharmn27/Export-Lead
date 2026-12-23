"""Optional AI analyst for ExportLead.

The app talks to any OpenAI-compatible chat completions endpoint:
  - OpenAI:      https://api.openai.com/v1
  - OpenRouter:  https://openrouter.ai/api/v1
  - Groq:        https://api.groq.com/openai/v1
  - Ollama:      http://127.0.0.1:11434/v1  (local, no key needed)
  - Any custom compatible URL.

The API key is stored only in data/ai_settings.json on this computer. It is
never sent back to the browser. The user triggers every request by hand.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SETTINGS_PATH = DATA / "ai_settings.json"

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"

PRESETS = [
    {
        "id": "openai",
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "needs_key": True,
        "note": "Paid API key from platform.openai.com.",
    },
    {
        "id": "openrouter",
        "label": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openai/gpt-4o-mini",
        "needs_key": True,
        "note": "One key for many models. Check the model name on openrouter.ai.",
    },
    {
        "id": "groq",
        "label": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "needs_key": True,
        "note": "Fast open models. Model names can change.",
    },
    {
        "id": "ollama",
        "label": "Ollama (local, free)",
        "base_url": "http://127.0.0.1:11434/v1",
        "model": "llama3.1",
        "needs_key": False,
        "note": "Runs on this computer. Install Ollama and pull a model first.",
    },
    {
        "id": "custom",
        "label": "Custom OpenAI-compatible API",
        "base_url": "",
        "model": "",
        "needs_key": True,
        "note": "Enter the base URL, model name and key.",
    },
]


class AIError(ValueError):
    """A user-facing AI error."""


def _read_settings() -> dict:
    try:
        raw = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except (OSError, ValueError):
        return {}


def get_settings() -> dict:
    saved = _read_settings()
    base_url = (
        os.environ.get("EXPORTLEAD_AI_URL")
        or saved.get("base_url")
        or DEFAULT_BASE_URL
    )
    model = os.environ.get("EXPORTLEAD_AI_MODEL") or saved.get("model") or DEFAULT_MODEL
    key = (
        os.environ.get("EXPORTLEAD_AI_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or saved.get("api_key")
        or ""
    )
    return {"base_url": str(base_url).strip(), "model": str(model).strip(), "api_key": str(key).strip()}


def _is_local(base_url: str) -> bool:
    low = (base_url or "").lower()
    return "127.0.0.1" in low or "localhost" in low or "0.0.0.0" in low


def public_settings() -> dict:
    cfg = get_settings()
    key = cfg["api_key"]
    configured = bool(cfg["base_url"] and cfg["model"]) and (bool(key) or _is_local(cfg["base_url"]))
    return {
        "configured": configured,
        "base_url": cfg["base_url"],
        "model": cfg["model"],
        "key_set": bool(key),
        "key_hint": (key[-4:] if len(key) >= 4 else ""),
        "env_key": bool(os.environ.get("EXPORTLEAD_AI_KEY") or os.environ.get("OPENAI_API_KEY")),
        "presets": PRESETS,
    }


def save_settings(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise AIError("Invalid settings.")
    base_url = str(payload.get("base_url") or "").strip().rstrip("/")
    model = str(payload.get("model") or "").strip()
    if not base_url.startswith(("http://", "https://")):
        raise AIError("Base URL must start with http:// or https://")
    if not model:
        raise AIError("Add a model name.")
    saved = _read_settings()
    if payload.get("clear_key"):
        key = ""
    elif "api_key" in payload and str(payload.get("api_key") or "").strip():
        key = str(payload["api_key"]).strip()
    else:
        key = str(saved.get("api_key") or "").strip()
    DATA.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(
        json.dumps({"base_url": base_url, "model": model, "api_key": key}, indent=2),
        encoding="utf-8",
    )
    return public_settings()


def _endpoint(base_url: str) -> str:
    base = base_url.strip().rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return base + "/chat/completions"


def _chat(messages: list[dict], max_tokens: int = 1200, temperature: float = 0.2) -> dict:
    cfg = get_settings()
    base_url = cfg["base_url"]
    model = cfg["model"]
    if not base_url or not model:
        raise AIError("AI is not set up. Add a base URL and model in AI settings.")
    if not _is_local(base_url) and not cfg["api_key"]:
        raise AIError("Add an API key in AI settings, or use a local model such as Ollama.")
    url = _endpoint(base_url)
    body = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if cfg["api_key"]:
        headers["Authorization"] = f"Bearer {cfg['api_key']}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
            parsed = json.loads(err_body)
            detail = str((parsed.get("error") or {}).get("message") or parsed.get("message") or err_body)[:300]
        except Exception:
            detail = ""
        if exc.code in (401, 403):
            raise AIError("The AI provider rejected the API key. Check the key in AI settings.") from exc
        if exc.code == 404:
            raise AIError("The AI endpoint or model was not found. Check the base URL and model name.") from exc
        if exc.code == 429:
            raise AIError("The AI provider is rate limited or out of credit. Wait a moment or check your plan.") from exc
        raise AIError(f"The AI provider returned HTTP {exc.code}. {detail}".strip()) from exc
    except urllib.error.URLError as exc:
        raise AIError(f"Could not reach the AI provider at {base_url}. Check the internet connection and base URL.") from exc
    except TimeoutError as exc:
        raise AIError("The AI provider took too long to answer. Try again.") from exc
    try:
        payload = json.loads(raw)
        content = payload["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise AIError("The AI provider returned an unexpected answer.") from exc
    if isinstance(content, list):
        content = " ".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
    usage = payload.get("usage") if isinstance(payload, dict) else None
    return {"answer": str(content or "").strip(), "model": payload.get("model") or model, "usage": usage or {}}


SYSTEM_PROMPT = """You are a co-founder and export sales analyst for an Indian exporter.
Use only the data in the user message. Do not invent buyer names, contacts, numbers or events.
If data is missing, say so plainly. Write in simple English with short sentences. Use the active voice.
Do not give legal, tax or financial guarantees. Buyer scores are a guide, not proof.

When the user asks for an analysis, answer in four short sections:
1. What the data shows (numbers and dates).
2. Best potential buyers and why (use only buyer names and facts in the data).
3. Trends, risks and data gaps.
4. Next actions (small, practical steps).

If the user asks a specific question, answer it first, then add any important warning from the data."""


def analyze_tdb(summary: dict, question: str = "") -> dict:
    prompt = "Uploaded TDB export summary (JSON):\n" + json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
    if question.strip():
        prompt += "\n\nUser question: " + question.strip()
    else:
        prompt += "\n\nUser question: Analyse this data. Name the best potential buyers and the key trends."
    result = _chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]
    )
    return result


def test_connection() -> dict:
    result = _chat(
        [
            {"role": "system", "content": "You are a connection test. Reply with one short word: OK"},
            {"role": "user", "content": "Reply OK."},
        ],
        max_tokens=20,
        temperature=0.0,
    )
    return {"answer": result["answer"], "model": result["model"]}
