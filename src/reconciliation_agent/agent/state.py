"""Agent state definition for LangGraph."""

from typing import Annotated

from typing_extensions import TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State that flows through the LangGraph ReAct cycle.

    Attributes:
        messages: Conversation history with add_messages reducer
        discrepancies: Accumulated discrepancy descriptions
        iteration_count: Current iteration to prevent infinite loops
        should_continue: Whether the agent should keep reasoning
        guardrail_passed: Whether the output passed security checks
    """

    messages: Annotated[list[BaseMessage], add_messages]
    discrepancies: list[str]
    iteration_count: int
    should_continue: bool
    guardrail_passed: bool
