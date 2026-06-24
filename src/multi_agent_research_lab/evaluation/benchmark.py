"""Benchmark skeleton for single-agent vs multi-agent."""

from collections.abc import Callable
from time import perf_counter

from multi_agent_research_lab.core.schemas import BenchmarkMetrics
from multi_agent_research_lab.core.state import ResearchState

Runner = Callable[[str], ResearchState]


def run_benchmark(
    run_name: str, query: str, runner: Runner
) -> tuple[ResearchState, BenchmarkMetrics]:
    """Measure latency and return a placeholder metric object."""
    started = perf_counter()
    state = runner(query)
    latency = perf_counter() - started

    # Calculate estimated token cost
    total_cost = sum([res.metadata.get("cost_usd", 0) or 0 for res in state.agent_results])

    # Dummy quality score based on citations (e.g. [1], [2])
    citations = state.final_answer.count("[") if state.final_answer else 0
    quality_score = min(10.0, citations * 2.0) if citations else 5.0
    if not state.final_answer:
        quality_score = 0.0

    metrics = BenchmarkMetrics(
        run_name=run_name,
        latency_seconds=latency,
        estimated_cost_usd=total_cost,
        quality_score=quality_score,
        notes=f"Total agents run: {len(state.agent_results)}",
    )
    return state, metrics
