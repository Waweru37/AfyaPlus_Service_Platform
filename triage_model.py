# triage_model.py - AfyaPlus triage inference (Token Harbor / OpenRouter with deterministic fallback).
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

URGENT_WORDS = ["chest pain", "bleeding", "unconscious", "cannot breathe", "difficulty breathing"]

SYSTEM_PROMPT = (
    "You are the AfyaPlus clinical triage router. Do not diagnose or prescribe. "
    "Return strict JSON with keys 'urgency' ('high' or 'low') and 'advice' (1-2 concise operational sentences)."
)


def _fallback_stub(message: str) -> dict:
    text = message.lower()
    if any(word in text for word in URGENT_WORDS):
        return {
            "urgency": "high",
            "advice": "Red-flag symptom detected. Escalate immediately and go to the nearest emergency clinic.",
            "model_used": "triage-deterministic-fallback",
        }
    return {
        "urgency": "low",
        "advice": "Routine symptoms noted. Monitor closely and book a standard clinic visit if symptoms persist.",
        "model_used": "triage-deterministic-fallback",
    }


def triage_model(message: str, county: str = "") -> dict:
    """Return urgency, advice, and model_used using DeepSeek/Nemotron, falling back safely if offline."""
    th_key = os.getenv("TOKENHARBOR_API_KEY", "").strip()
    or_key = os.getenv("OPENROUTER_API_KEY", "").strip()

    candidates = []
    if th_key:
        candidates.append((
            OpenAI(api_key=th_key, base_url=os.getenv("TOKENHARBOR_BASE_URL", "https://tokenharbor.ai/v1"), timeout=8.0),
            os.getenv("TOKENHARBOR_MODEL", "deepseek-v4.1-flash:free"),
        ))
    if or_key:
        candidates.append((
            OpenAI(api_key=or_key, base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"), timeout=8.0),
            os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free"),
        ))

    for client, model_name in candidates:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"County: {county or 'Unspecified'}\nMessage: {message}"},
                ],
                response_format={"type": "json_object"},
                temperature=0.0,
                max_tokens=140,
            )
            parsed = json.loads(resp.choices[0].message.content)
            urgency = str(parsed.get("urgency", "low")).lower()
            if urgency not in {"high", "low"}:
                urgency = "high" if any(w in message.lower() for w in URGENT_WORDS) else "low"
            advice = str(parsed.get("advice", "")).strip() or "Consult an AfyaPlus clinical provider."
            return {"urgency": urgency, "advice": advice, "model_used": model_name}
        except Exception:
            continue

    return _fallback_stub(message)
