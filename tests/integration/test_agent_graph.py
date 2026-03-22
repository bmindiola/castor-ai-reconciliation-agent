"""Integration tests for the agent graph structure."""

from langchain_core.messages import AIMessage, HumanMessage

from reconciliation_agent.agent.nodes import should_continue
from reconciliation_agent.agent.state import AgentState


class TestAgentState:
    def test_initial_state(self):
        state: AgentState = {
            "messages": [],
            "discrepancies": [],
            "iteration_count": 0,
            "should_continue": True,
            "guardrail_passed": True,
        }
        assert state["iteration_count"] == 0
        assert state["should_continue"] is True


class TestDecisionRouting:
    def test_continue_when_tool_calls(self):
        msg = AIMessage(content="", tool_calls=[{"name": "get_erp_data", "args": {"order_id": "4402"}, "id": "1"}])
        state: AgentState = {
            "messages": [msg],
            "discrepancies": [],
            "iteration_count": 1,
            "should_continue": True,
            "guardrail_passed": True,
        }
        result = should_continue(state)
        assert result == "tools"

    def test_stop_when_no_tool_calls(self):
        msg = AIMessage(content="Final answer here")
        state: AgentState = {
            "messages": [msg],
            "discrepancies": [],
            "iteration_count": 1,
            "should_continue": False,
            "guardrail_passed": True,
        }
        result = should_continue(state)
        assert result == "guardrail"

    def test_stop_when_human_message(self):
        msg = HumanMessage(content="Hello")
        state: AgentState = {
            "messages": [msg],
            "discrepancies": [],
            "iteration_count": 1,
            "should_continue": True,
            "guardrail_passed": True,
        }
        result = should_continue(state)
        assert result == "guardrail"
