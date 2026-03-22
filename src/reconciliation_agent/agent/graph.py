"""LangGraph StateGraph with ReAct cycle for reconciliation."""

from langgraph.graph import END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from ..adapters.erp_adapter import MockERPAdapter
from ..adapters.llm_adapter import LangChainLLMAdapter
from ..adapters.vectorstore_adapter import ChromaDBAdapter
from ..agent.nodes import (
    create_reason_node,
    create_tool_node,
    guardrail,
    should_continue,
)
from ..agent.state import AgentState
from ..agent.tools import create_tools
from ..config.settings import Settings


def build_graph(settings: Settings):
    """Build the LangGraph StateGraph with ReAct loop.

    Flow: reason -> (tools -> reason)* -> guardrail -> END
    """
    erp = MockERPAdapter()
    llm_adapter = LangChainLLMAdapter(settings)
    vectorstore = ChromaDBAdapter(settings)
    tools = create_tools(erp, vectorstore)

    # Bind tools to the LLM
    llm_with_tools = llm_adapter.chat_model.bind_tools(tools)

    # Create nodes
    reason_node = create_reason_node(llm_with_tools)
    tool_node = create_tool_node(tools)

    # Build graph
    graph: StateGraph = StateGraph(AgentState)  # type: ignore[arg-type]

    graph.add_node("reason", reason_node)
    graph.add_node("tools", tool_node)
    graph.add_node("guardrail", guardrail)

    # Entry point
    graph.set_entry_point("reason")

    # Conditional: after reasoning, either call tools or go to guardrail
    graph.add_conditional_edges("reason", should_continue, {"tools": "tools", "guardrail": "guardrail"})

    # After tools, go back to reason (ReAct loop)
    graph.add_edge("tools", "reason")

    # After guardrail, end
    graph.add_edge("guardrail", END)

    # Compile with memory checkpointer for session persistence
    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
