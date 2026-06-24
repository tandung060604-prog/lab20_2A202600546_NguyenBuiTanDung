"""Researcher agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient


class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = "researcher"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.sources` and `state.research_notes`."""
        search_client = SearchClient()
        llm_client = LLMClient()

        # 1. Search for documents
        sources = search_client.search(state.request.query, max_results=state.request.max_sources)
        state.sources.extend(sources)

        # 2. Summarize findings
        context = "\n\n".join(
            [f"[{i + 1}] {s.title} ({s.url}): {s.snippet}" for i, s in enumerate(sources)]
        )
        system_prompt = "You are a diligent researcher. Summarize the following search results to answer the user's query. Be factual and objective. Cite sources using [1], [2] etc."
        user_prompt = f"Query: {state.request.query}\n\nSources:\n{context}"

        response = llm_client.complete(system_prompt, user_prompt)

        state.research_notes = response.content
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
