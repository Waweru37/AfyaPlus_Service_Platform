# agent_api.py - agent behind its own authenticated API with trace ids.
import os
import logging
import time
from uuid import uuid4
from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from auth import current_user

load_dotenv()
logging.basicConfig(filename="agent_api.log", level=logging.INFO, format="%(asctime)s %(message)s")

app = FastAPI(title="AfyaPlus Logistics Agent API (Week 6 Capstone)", version="1.0.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@app.post("/ask-logistics")
async def ask_logistics(body: AskRequest, user: dict = Depends(current_user)):
    trace_id = uuid4().hex[:8]
    started = time.perf_counter()
    answer = await run_logistics_agent(body.question, trace_id=trace_id)
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    logging.info("trace=%s user=%s ms=%d question_chars=%d",
                 trace_id, user["sub"], elapsed_ms, len(body.question))
    return {"question": body.question, "answer": answer,
            "asked_by": user["sub"], "trace_id": trace_id}


async def run_logistics_agent(question: str, trace_id: str = None) -> str:
    """Run the Week 6 agent via the MCP adapter (DeepSeek/OpenRouter)."""
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.prebuilt import create_react_agent
    from langchain_openai import ChatOpenAI

    client = MultiServerMCPClient({
        "logistics": {"command": "python", "args": ["logistics_mcp.py"], "transport": "stdio"}
    })
    tools = await client.get_tools()

    th_key = os.getenv("TOKENHARBOR_API_KEY")
    if th_key:
        model = ChatOpenAI(model=os.getenv("TOKENHARBOR_MODEL", "deepseek-v4.1-flash"),
                           temperature=0,
                           base_url=os.getenv("TOKENHARBOR_BASE_URL", "https://tokenharbor.ai/v1"),
                           openai_api_key=th_key)
    else:
        model = ChatOpenAI(model=os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b"),
                           temperature=0,
                           base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
                           openai_api_key=os.getenv("OPENROUTER_API_KEY"))

    agent = create_react_agent(model, tools)
    result = await agent.ainvoke({"messages": [("user", question)]}, {"recursion_limit": 8})
    return result["messages"][-1].content
