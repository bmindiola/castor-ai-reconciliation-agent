"""Abstract ports - contracts that adapters must implement."""

from abc import ABC, abstractmethod
from decimal import Decimal

from .models import OrderData, Region, TaxRate


class ERPPort(ABC):
    @abstractmethod
    async def get_order(self, order_id: str) -> OrderData | None:
        ...

    @abstractmethod
    async def search_orders(self, query: str) -> list[OrderData]:
        ...

    @abstractmethod
    async def get_orders_by_region(self, region: Region) -> list[OrderData]:
        ...


class LLMPort(ABC):
    @abstractmethod
    async def invoke(self, prompt: str) -> str:
        ...

    @abstractmethod
    async def stream(self, prompt: str):
        """Yield tokens as they are generated."""
        ...


class VectorStorePort(ABC):
    @abstractmethod
    async def add_documents(self, texts: list[str], metadatas: list[dict]) -> None:
        ...

    @abstractmethod
    async def similarity_search(
        self, query: str, k: int = 4, filters: dict | None = None
    ) -> list[dict]:
        ...


class TaxServicePort(ABC):
    @abstractmethod
    def get_tax_rate(self, region: Region) -> TaxRate:
        ...

    @abstractmethod
    def calculate_expected_tax(self, amount: Decimal, region: Region) -> Decimal:
        ...
