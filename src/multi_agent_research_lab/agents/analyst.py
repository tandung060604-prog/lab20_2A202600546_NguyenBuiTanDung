"""Analyst agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient


class AnalystAgent(BaseAgent):
    """Turns research notes into structured insights."""

    name = "analyst"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.analysis_notes`."""
        llm_client = LLMClient()

        system_prompt = "You are a critical analyst. Read the following research notes. Extract key claims, compare viewpoints, and flag any weak evidence or missing information. Be concise and structured."
        user_prompt = f"Query: {state.request.query}\n\nResearch Notes:\n{state.research_notes}"

        response = llm_client.complete(system_prompt, user_prompt)

        state.analysis_notes = response.content
        state.agent_results.append(
            AgentResult(
                agent=AgentName(self.name),
                content=response.content,
                metadata={
                    "cost_usd": response.cost_usd,
                    "input_tokens": response.input_tokens,
                    "output_tokens": response.output_tokens,
                },
            )
        )

        return state
