from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseAgent(ABC):
    def __init__(self, api_key: str = None, model: str = "gpt-4o"):
        self.api_key = api_key
        self.model = model

    @abstractmethod
    def analyze(self, document_id: int, original_filename: str, financial_values: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Executes analysis on standard dictionary results parsed from the database.
        """
        pass
