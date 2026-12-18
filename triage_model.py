# triage_model.py - triage model (stand-in; swap for the Week 4 fine-tuned adapter).
URGENT_WORDS = ["chest pain", "bleeding", "unconscious", "cannot breathe"]


def triage_model(message: str) -> dict:
    """Return urgency + advice. Same shape as the fine-tuned model call."""
    text = message.lower()
    if any(word in text for word in URGENT_WORDS):
        return {"urgency": "high", "advice": "Please go to the nearest clinic now."}
    return {"urgency": "low", "advice": "Rest, drink fluids, and monitor your symptoms."}
