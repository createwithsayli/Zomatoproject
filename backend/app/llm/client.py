from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class LLMClient(ABC):
    @abstractmethod
    def complete(self, messages: List[Dict[str, str]], model: Optional[str] = None) -> str:
        """
        Sends chat completion messages to the LLM.
        Returns the raw response text (expected to be JSON).
        """
        pass
