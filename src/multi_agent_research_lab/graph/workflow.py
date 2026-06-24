"""LangGraph workflow skeleton."""

from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.state import ResearchState


from typing import Any
from langgraph.graph import StateGraph, END
from multi_agent_research_lab.agents.supervisor import SupervisorAgent
from multi_agent_research_lab.agents.researcher import ResearcherAgent
from multi_agent_research_lab.agents.analyst import AnalystAgent
from multi_agent_research_lab.agents.writer import WriterAgent
from multi_agent_research_lab.agents.critic import CriticAgent


class MultiAgentWorkflow:
    """Builds and runs the multi-agent graph."""

    def __init__(self) -> None:
        self.supervisor = SupervisorAgent()
        self.researcher = ResearcherAgent()
        self.analyst = AnalystAgent()
        self.writer = WriterAgent()
        self.critic = CriticAgent()

    def build(self) -> Any:
        """Create a LangGraph graph."""
        graph = StateGraph(ResearchState)

        # Add nodes
        graph.add_node("supervisor", self.supervisor.run)
        graph.add_node("researcher", self.researcher.run)
        graph.add_node("analyst", self.analyst.run)
        graph.add_node("writer", self.writer.run)

        # Edges
        graph.set_entry_point("supervisor")

        # Workers go back to supervisor
        graph.add_edge("researcher", "supervisor")
        graph.add_edge("analyst", "supervisor")
        graph.add_edge("writer", "supervisor")

        # Conditional edge from supervisor
        def router(state: ResearchState) -> str:
            route = state.route_history[-1] if state.route_history else "done"
            if route == "done":
                return END
            return route

        graph.add_conditional_edges("supervisor", router)

        return graph.compile()

    def run(self, state: ResearchState) -> ResearchState:
        """Execute the graph and return final state."""
        app = self.build()
        final_state = app.invoke(state)
        # LangGraph invoke returns the final state (which is a ResearchState instance)
        if isinstance(final_state, dict):
            # Just in case LangGraph converts it to a dict
            return ResearchState(**final_state)
        return final_state
