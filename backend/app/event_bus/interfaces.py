from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, Callable, Awaitable

class Event(ABC):
    """Abstract Base Class for all platform events."""
    
    def __init__(self, topic: str, payload: Dict[str, Any], event_id: str = None):
        self.topic = topic
        self.payload = payload
        self.timestamp = datetime.now(timezone.utc)
        self.event_id = event_id or ""

class EventPublisher(ABC):
    """Abstract interface for publishing events to the bus."""

    @abstractmethod
    async def publish(self, event: Event) -> None:
        """Publish an event to a specific topic channel."""
        pass

class EventSubscriber(ABC):
    """Abstract interface for subscribing to event topic channels."""

    @abstractmethod
    async def subscribe(self, topic: str, callback: Callable[[Event], Awaitable[None]]) -> None:
        """Register a handler callback function for a specific topic."""
        pass
