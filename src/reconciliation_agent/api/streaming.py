"""SSE streaming support for LangGraph agent events."""

import json
import logging
from collections.abc import AsyncGenerator

from langchain_core.messages import HumanMessage

from ..agent.state import AgentState

logger = logging.getLogger(__name__)


async def stream_agent_events(
    graph, prompt: str, session_id: str
) -> AsyncGenerator[str, None]:
    """Async generator that yields SSE events from the agent graph.

    Events:
    - status: Node transition updates ("Consulting ERP...", "Analyzing taxes...")
    - token: Individual LLM tokens
    - error: Error events
    - done: Final event
    """
    config = {"configurable": {"thread_id": session_id}}
    input_state: AgentState = {
        "messages": [HumanMessage(content=prompt)],
        "discrepancies": [],
        "iteration_count": 0,
        "should_continue": True,
        "guardrail_passed": True,
    }

    node_labels = {
        "reason": "Reasoning about the query...",
        "tools": "Consulting tools...",
        "guardrail": "Validating response...",
    }

    try:
        async for event in graph.astream_events(input_state, config=config, version="v2"):
            kind = event.get("event", "")

            if kind == "on_chain_start" and event.get("name") in node_labels:
                node_name = event["name"]
                yield _sse_event("status", node_labels.get(node_name, node_name))

            elif kind == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                if chunk and chunk.content:
                    yield _sse_event("token", str(chunk.content))

            elif kind == "on_tool_start":
                tool_name = event.get("name", "unknown")
                yield _sse_event("status", f"Executing: {tool_name}")

            elif kind == "on_tool_end":
                yield _sse_event("status", "Tool completed")

    except Exception as e:
        logger.exception("Error during streaming")
        yield _sse_event("error", str(e))

    yield _sse_event("done", "")


def _sse_event(event_type: str, data: str) -> dict:
    """Format as SSE event dict for EventSourceResponse."""
    return {"event": event_type, "data": data}
