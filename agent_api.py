# agent_api.py - agent behind its own authenticated API with trace ids.
import logging
import os
import sys
import time
from uuid import uuid4
from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from auth import current_user

load_dotenv()
logging.basicConfig(
    filename="agent_api.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

app = FastAPI(title="AfyaPlus Logistics Agent API", version="1.0.0")

AGENT_SYSTEM_PROMPT = (
    "You are the AfyaPlus health-logistics assistant. Use ONLY the provided MCP logistics tools "
    "(check_stock, plan_delivery_route, get_delivery_eta). "
    "If the user asks for information outside clinic stock or delivery routing (such as patient records, "
    "vital signs, prescriptions, or personal data), state plainly: 'The available data cannot answer this.' "
    "and explain what data the tools cover. Never invent facts or numbers."
)


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)


@app.get("/health")
def health():
    return {"service": "afyaplus-agent-api", "version": "1.0.0", "status": "ok"}


@app.post("/ask-logistics")
async def ask_logistics(body: AskRequest, user: dict = Depends(current_user)):
    trace_id = uuid4().hex[:8]
    started = time.perf_counter()
    answer, tool_trace = await run_logistics_agent(body.question, trace_id=trace_id)
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    logging.info(
        "trace=%s user=%s ms=%d tools=%s question_chars=%d",
        trace_id,
        user["sub"],
        elapsed_ms,
        ",".join(tool_trace) if tool_trace else "none",
        len(body.question),
    )
    return {
        "question": body.question,
        "answer": answer,
        "tools_called": tool_trace,
        "asked_by": user["sub"],
        "trace_id": trace_id,
    }


async def run_logistics_agent(question: str, trace_id: str | None = None) -> tuple[str, list[str]]:
    """Run the Week 6 agent via the MCP adapter (DeepSeek V4.1 Flash / NVIDIA Nemotron)."""
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.prebuilt import create_react_agent
    from langchain_openai import ChatOpenAI

    mcp_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logistics_mcp.py")
    client = MultiServerMCPClient({
        "logistics": {"command": sys.executable, "args": [mcp_script], "transport": "stdio"}
    })
    tools = await client.get_tools()

    th_key = os.getenv("TOKENHARBOR_API_KEY", "").strip()
    if th_key:
        model = ChatOpenAI(
            model=os.getenv("TOKENHARBOR_MODEL", "deepseek-v4.1-flash:free"),
            temperature=0,
            max_tokens=320,
            base_url=os.getenv("TOKENHARBOR_BASE_URL", "https://tokenharbor.ai/v1"),
            openai_api_key=th_key,
        )
    else:
        model = ChatOpenAI(
            model=os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free"),
            temperature=0,
            max_tokens=320,
            base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        )

    agent = create_react_agent(model, tools, prompt=AGENT_SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [("user", question)]}, {"recursion_limit": 8})

    called_tools = []
    for msg in result["messages"]:
        tcalls = getattr(msg, "tool_calls", None)
        if tcalls:
            for tc in tcalls:
                called_tools.append(f"{tc.get('name')}({tc.get('args')})")

    return result["messages"][-1].content, called_tools
