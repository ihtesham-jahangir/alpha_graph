"""Base tool classes and utilities."""

from langchain_core.tools import BaseTool as LangChainBaseTool
from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseTool(LangChainBaseTool, ABC):
    """Base tool class for the framework."""
    
    @abstractmethod
    def _run(self, *args, **kwargs) -> Any:
        """Run the tool synchronously."""
        pass
    
    @abstractmethod
    async def _arun(self, *args, **kwargs) -> Any:
        """Run the tool asynchronously."""
        pass