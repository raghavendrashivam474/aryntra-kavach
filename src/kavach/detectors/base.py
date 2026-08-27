from abc import ABC, abstractmethod
from typing import List
from kavach.types import Finding


class BaseDetector(ABC):
    """Abstract interface for all Kavach detectors."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def detect(self, text: str) -> List[Finding]:
        """Inspects text and returns a list of detected Findings."""
        pass
