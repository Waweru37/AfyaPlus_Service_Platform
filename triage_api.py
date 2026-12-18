# triage_api.py - secured, validated, rate-limited triage service.
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from auth import check_password, create_token, current_user
from rate_limit import check_rate_limit
from triage_model import triage_model

app = FastAPI(title="AfyaPlus Triage API", version="1.0.0")


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class TriageRequest(BaseModel):
    patient_message: str = Field(min_length=5, max_length=1000)
    county: str = Field(min_length=2, max_length=40)


class TriageResponse(BaseModel):
    urgency: str
    advice: str
    model_used: str


@app.get("/health")
def health():
    return {"service": "afyaplus-triage-api", "version": "1.0.0", "status": "ok"}


@app.post("/token")
def login(body: LoginRequest):
    if not check_password(body.username, body.password):
        raise HTTPException(status_code=401, detail="Wrong username or password.")
    return {"access_token": create_token(body.username), "token_type": "bearer"}


@app.post("/triage", response_model=TriageResponse)
def triage(request: TriageRequest, user: dict = Depends(current_user)):
    if user.get("role") != "coordinator":
        raise HTTPException(status_code=403, detail="Forbidden: coordinator role required.")
    check_rate_limit(user["sub"])
    try:
        result = triage_model(request.patient_message, county=request.county)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="The model is unavailable. Please try again shortly.",
        )
    return {
        "urgency": result["urgency"],
        "advice": result["advice"],
        "model_used": result["model_used"],
    }
