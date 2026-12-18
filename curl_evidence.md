# FastAPI Security & Validation Evidence (Deliverable 1)

### 1. Unprotected Health Probe (200)
```bash
curl -i http://127.0.0.1:8000/health
```
**HTTP 200**
```json
{
  "service": "afyaplus-triage-api",
  "version": "1.0.0",
  "status": "ok"
}
```

### 2. JWT Login — Coordinator (`mercy`) (200)
```bash
curl -X POST http://127.0.0.1:8000/token -H "Content-Type: application/json" -d '{"username":"mercy","password":"logistics2026"}'
```
**HTTP 200**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJtZXJjeSIsInJvbGUiOiJjb29yZGluYXRvciIsImlhdCI6MTc5NzYxNjYxMSwiZXhwIjoxNzk3NjE4NDExfQ.m0Gp2cC5cwiSYG9pYVkJzgztlAIUVLWPwQvEw2dTmA8",
  "token_type": "bearer"
}
```

### 3. Authenticated Triage Request — Coordinator (200)
```bash
curl -X POST http://127.0.0.1:8000/triage -H "Authorization: Bearer <COORDINATOR_TOKEN>" -H "Content-Type: application/json" -d '{"patient_message":"I have chest pain and shortness of breath","county":"Kisumu"}'
```
**HTTP 200**
```json
{
  "urgency": "high",
  "advice": "Chest pain with shortness of breath needs immediate emergency assessment. Call emergency services or go to the nearest hospital emergency department now; do not wait for routine care.",
  "model_used": "deepseek-v4.1-flash:free"
}
```

### 4. Unauthenticated Request Rejected (401)
```bash
curl -X POST http://127.0.0.1:8000/triage -H "Content-Type: application/json" -d '{"patient_message":"I have chest pain","county":"Kisumu"}'
```
**HTTP 401**
```json
{
  "detail": "Not authenticated"
}
```

### 5. Wrong Role (`guest` viewer) Rejected (403)
```bash
curl -X POST http://127.0.0.1:8000/triage -H "Authorization: Bearer <VIEWER_TOKEN>" -H "Content-Type: application/json" -d '{"patient_message":"I have chest pain","county":"Kisumu"}'
```
**HTTP 403**
```json
{
  "detail": "Forbidden: coordinator role required."
}
```

### 6. Invalid Input Schema Rejected (422)
```bash
curl -X POST http://127.0.0.1:8000/triage -H "Authorization: Bearer <COORDINATOR_TOKEN>" -H "Content-Type: application/json" -d '{"patient_message":"hi","county":"Kisumu"}'
```
**HTTP 422**
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "patient_message"
      ],
      "msg": "String should have at least 5 characters",
      "input": "hi",
      "ctx": {
        "min_length": 5
      }
    }
  ]
}
```
