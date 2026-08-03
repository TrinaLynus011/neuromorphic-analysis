import asyncio
from app.event_bus.interfaces import Event
from app.event_bus.registry import EventRegistry
from app.core.logging.logger import logger

class EventDispatcher:
    """Dispatches events asynchronously to registered subscribers."""
    
    def __init__(self, registry: EventRegistry):
        self.registry = registry

    async def dispatch(self, event: Event) -> None:
        """Asynchronously triggers all subscribed handler functions for an event's topic."""
        handlers = self.registry.get_subscribers(event.topic)
        if not handlers:
            logger.debug("No active subscribers registered for event topic", topic=event.topic)
            return

        logger.debug(
            "Dispatching event",
            topic=event.topic,
            handler_count=len(handlers),
            timestamp=str(event.timestamp)
        )
        
        # Execute callbacks concurrently in background tasks
        tasks = [asyncio.create_task(handler(event)) for handler in handlers]
        await asyncio.gather(*tasks, return_exceptions=True)
