"""Model-agnostic LLM adapter supporting OpenAI and Azure OpenAI."""

from collections.abc import AsyncIterator

from pydantic import SecretStr
from langchain_openai import AzureChatOpenAI, ChatOpenAI
from langchain_core.messages import HumanMessage

from ..config.settings import Settings
from ..domain.ports import LLMPort


class LangChainLLMAdapter(LLMPort):
    """Wraps LangChain chat models behind the LLMPort interface."""

    def __init__(self, settings: Settings) -> None:
        if settings.use_azure:
            self._llm = AzureChatOpenAI(
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=SecretStr(settings.azure_openai_api_key),
                azure_deployment=settings.azure_openai_deployment,
                api_version=settings.azure_openai_api_version,
                temperature=settings.llm_temperature,
            )
        else:
            self._llm = ChatOpenAI(
                model=settings.llm_model,
                api_key=SecretStr(settings.openai_api_key),
                temperature=settings.llm_temperature,
            )

    @property
    def chat_model(self):
        """Expose underlying chat model for LangGraph integration."""
        return self._llm

    async def invoke(self, prompt: str) -> str:
        response = await self._llm.ainvoke([HumanMessage(content=prompt)])
        return str(response.content)

    async def stream(self, prompt: str) -> AsyncIterator[str]:
        async for chunk in self._llm.astream([HumanMessage(content=prompt)]):
            if chunk.content:
                yield str(chunk.content)
