"""Search client abstraction for ResearcherAgent."""

import json
import os
import urllib.request

from multi_agent_research_lab.core.schemas import SourceDocument


class SearchClient:
    """Provider-agnostic search client skeleton."""

    def search(self, query: str, max_results: int = 5) -> list[SourceDocument]:
        """Search for documents relevant to a query."""
        api_key = os.environ.get("TAVILY_API_KEY")
        if not api_key:
            print(f"Warning: TAVILY_API_KEY not found. Using mock search for '{query}'")
            return [
                SourceDocument(
                    title=f"Mock result 1 for {query}",
                    url="https://example.com/mock1",
                    snippet=f"GraphRAG is a state-of-the-art technique combining knowledge graphs with RAG to improve reasoning over complex documents. {query}",
                    metadata={"source": "mock"},
                ),
                SourceDocument(
                    title=f"Mock result 2 for {query}",
                    url="https://example.com/mock2",
                    snippet=f"Recent advancements in multi-agent systems show that specialized agents (researcher, analyst) outperform single generalist agents. {query}",
                    metadata={"source": "mock"},
                ),
            ]

        req = urllib.request.Request(
            "https://api.tavily.com/search",
            headers={"Content-Type": "application/json"},
            data=json.dumps(
                {
                    "api_key": api_key,
                    "query": query,
                    "search_depth": "basic",
                    "max_results": max_results,
                }
            ).encode("utf-8"),
        )
        try:
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                results = []
                for res in data.get("results", []):
                    results.append(
                        SourceDocument(
                            title=res.get("title", "No Title"),
                            url=res.get("url"),
                            snippet=res.get("content", ""),
                            metadata={"score": res.get("score")},
                        )
                    )
                return results
        except Exception as e:
            print(f"Tavily search failed: {e}")
            return []
