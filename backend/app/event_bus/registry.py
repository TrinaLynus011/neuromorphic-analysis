from typing import Dict, List, Callable, Awaitable
from app.event_bus.interfaces import Event

class EventRegistry:
    """Registry maintaining active topic-subscriber handler associations."""
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Event], Awaitable[None]]]] = {}

    def register(self, topic: str, callback: Callable[[Event], Awaitable[None]]) -> None:
        """Add a callback listener to a topic."""
        if topic not in self._subscribers:
            self._subscribers[topic] = []
        self._subscribers[topic].append(callback)

    def get_subscribers(self, topic: str) -> List[Callable[[Event], Awaitable[None]]]:
        """Fetch all registered callback listeners for a topic."""
        return self._subscribers.get(topic, [])
