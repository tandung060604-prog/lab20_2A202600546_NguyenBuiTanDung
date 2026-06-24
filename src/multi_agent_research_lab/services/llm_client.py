"""LLM client abstraction.

Production note: agents should depend on this interface instead of importing an SDK directly.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI


class LLMClient:
    """Provider-agnostic LLM client skeleton."""

    def __init__(self, model_name: str = "gemini-2.5-flash-lite"):
        self.model_name = model_name
        self.llm = ChatGoogleGenerativeAI(model=model_name)

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a model completion."""
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]

        response = self.llm.invoke(messages)

        # Extract token usage if available
        input_tokens = None
        output_tokens = None
        cost_usd = None

        if response.response_metadata and "token_usage" in response.response_metadata:
            usage = response.response_metadata["token_usage"]
            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens
            # Rough estimation for gemini-1.5-flash (e.g. $0.075 / 1M input, $0.3 / 1M output)
            cost_usd = (input_tokens * 0.075 / 1000000) + (output_tokens * 0.3 / 1000000)

        return LLMResponse(
            content=str(response.content),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
        )
