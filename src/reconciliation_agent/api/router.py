"""API routes for the reconciliation agent."""

import uuid
import logging

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse
from langchain_core.messages import HumanMessage

from ..agent.state import AgentState
from ..api.schemas import QueryRequest, QueryResponse
from ..api.streaming import stream_agent_events

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["reconciliation"])


@router.post("/query", response_model=QueryResponse)
async def query(request: Request, body: QueryRequest):
    """Process a reconciliation query and return the full response."""
    graph = request.app.state.graph
    session_id = body.session_id or str(uuid.uuid4())

    config = {"configurable": {"thread_id": session_id}}
    input_state: AgentState = {
        "messages": [HumanMessage(content=body.prompt)],
        "discrepancies": [],
        "iteration_count": 0,
        "should_continue": True,
        "guardrail_passed": True,
    }

    result = await graph.ainvoke(input_state, config=config)

    # Extract final answer from last AI message
    answer = ""
    for msg in reversed(result["messages"]):
        if hasattr(msg, "content") and msg.content and not getattr(msg, "tool_calls", None):
            answer = str(msg.content)
            break

    return QueryResponse(
        answer=answer,
        session_id=session_id,
    )


@router.post("/query/stream")
async def query_stream(request: Request, body: QueryRequest):
    """Process a reconciliation query with SSE streaming."""
    graph = request.app.state.graph
    session_id = body.session_id or str(uuid.uuid4())

    return EventSourceResponse(
        stream_agent_events(graph, body.prompt, session_id)
    )


@router.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}
