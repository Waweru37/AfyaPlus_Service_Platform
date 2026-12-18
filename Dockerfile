FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=120 --retries=5 -r requirements.txt
COPY auth.py rate_limit.py triage_model.py triage_api.py clinics.json logistics_mcp.py agent_api.py ./
EXPOSE 8000
CMD ["uvicorn", "triage_api:app", "--host", "0.0.0.0", "--port", "8000"]
