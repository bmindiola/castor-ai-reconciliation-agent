"""LangGraph node functions for the ReAct cycle."""

import logging

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.prebuilt import ToolNode

from ..agent.prompts import SYSTEM_PROMPT
from ..agent.state import AgentState
from ..security.guardrails import validate_output

logger = logging.getLogger(__name__)

MAX_ITERATIONS = 10


def create_reason_node(llm_with_tools):
    """Create the reasoning node that invokes the LLM."""

    async def reason(state: AgentState) -> dict:
        messages = state["messages"]

        # Inject system prompt if not present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

        response = await llm_with_tools.ainvoke(messages)

        return {
            "messages": [response],
            "iteration_count": state.get("iteration_count", 0) + 1,
        }

    return reason


def create_tool_node(tools):
    """Create the tool executor node."""
    return ToolNode(tools)


async def decision(state: AgentState) -> dict:
    """Decide whether to continue the ReAct loop or finalize."""
    messages = state["messages"]
    last_message = messages[-1]
    iteration_count = state.get("iteration_count", 0)

    # Stop if max iterations reached
    if iteration_count >= MAX_ITERATIONS:
        logger.warning("Max iterations reached (%d), forcing stop", MAX_ITERATIONS)
        return {"should_continue": False}

    # Continue if the LLM wants to call tools
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return {"should_continue": True}

    # Otherwise, the LLM has produced a final answer
    return {"should_continue": False}


async def guardrail(state: AgentState) -> dict:
    """Validate the final output before returning to the user."""
    messages = state["messages"]
    last_message = messages[-1]

    if isinstance(last_message, AIMessage) and last_message.content:
        content = str(last_message.content)
        is_safe, sanitized = validate_output(content)

        if not is_safe:
            logger.warning("Guardrail triggered: output was sanitized")
            return {
                "messages": [AIMessage(content=sanitized)],
                "guardrail_passed": False,
            }

    return {"guardrail_passed": True}


def should_continue(state: AgentState) -> str:
    """Router function for conditional edges."""
    messages = state["messages"]
    last_message = messages[-1]

    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "guardrail"
