from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseParser(ABC):
    @abstractmethod
    def parse(self, filepath: str, document_id: int, original_filename: str) -> Dict[str, Any]:
        """
        Parses a document file and returns a standardized document JSON dict.
        """
        pass
