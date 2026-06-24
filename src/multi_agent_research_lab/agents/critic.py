"""Optional critic agent skeleton for bonus work."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient


class CriticAgent(BaseAgent):
    """Optional fact-checking and safety-review agent."""

    name = "critic"

    def run(self, state: ResearchState) -> ResearchState:
        """Validate final answer and append findings."""
        llm_client = LLMClient()

        system_prompt = "You are a strict reviewer. Check the final answer for factual errors or lack of citations based on the notes. Return 'PASS' if it is good, or provide specific suggestions for improvement."
        user_prompt = (
            f"Research Notes:\n{state.research_notes}\n\nFinal Answer:\n{state.final_answer}"
        )

        response = llm_client.complete(system_prompt, user_prompt)

        if "PASS" not in response.content:
            state.errors.append(f"Critic Feedback: {response.content}")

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
