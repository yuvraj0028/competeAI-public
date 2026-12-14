from abc import ABC, abstractmethod

class Collector(ABC):
    @abstractmethod
    def collect(self, org_id: int, since) -> list[dict]:
        """Collect data for the weekly digest. Returns list of dict items."""
        pass

# Simple registry
_collectors: dict[str, type[Collector]] = {}

def register_collector(key: str, cls: type[Collector]):
    _collectors[key] = cls

def get_collectors() -> dict[str, Collector]:
    return {k: cls() for k, cls in _collectors.items()}
