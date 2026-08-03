from typing import Callable, Awaitable
from app.event_bus.interfaces import Event, EventPublisher, EventSubscriber
from app.event_bus.registry import EventRegistry
from app.event_bus.dispatcher import EventDispatcher
from app.core.logging.logger import logger

class ConcreteEvent(Event):
    """Simple payload-carrying platform event implementation."""
    pass

class InProcessEventBus(EventPublisher, EventSubscriber):
    """In-process, asynchronous in-memory event bus implementation."""
    
    def __init__(self, registry: EventRegistry, dispatcher: EventDispatcher):
        self.registry = registry
        self.dispatcher = dispatcher

    async def publish(self, event: Event) -> None:
        """Publishes an event to the local in-memory event loop dispatcher."""
        await self.dispatcher.dispatch(event)

    async def subscribe(self, topic: str, callback: Callable[[Event], Awaitable[None]]) -> None:
        """Register a local callback handler for a topic."""
        self.registry.register(topic, callback)
        logger.info("Local subscriber registered to topic channel", topic=topic)

class KafkaEventBus(EventPublisher, EventSubscriber):
    """
    FUTURE WORK PLACEHOLDER: Kafka-backed event bus adapter.
    Translates publish requests into confluent-kafka payloads.
    """
    
    def __init__(self, brokers: str):
        self.brokers = brokers

    async def publish(self, event: Event) -> None:
        logger.info("PLACEHOLDER: Publishing event to Kafka broker", topic=event.topic, brokers=self.brokers)

    async def subscribe(self, topic: str, callback: Callable[[Event], Awaitable[None]]) -> None:
        logger.info("PLACEHOLDER: Subscribing to Kafka topic consumer group", topic=topic)

class RabbitMQEventBus(EventPublisher, EventSubscriber):
    """
    FUTURE WORK PLACEHOLDER: RabbitMQ/AMQP-backed event bus adapter.
    """
    
    def __init__(self, connection_url: str):
        self.connection_url = connection_url

    async def publish(self, event: Event) -> None:
        logger.info("PLACEHOLDER: Publishing event to RabbitMQ exchange", topic=event.topic)

    async def subscribe(self, topic: str, callback: Callable[[Event], Awaitable[None]]) -> None:
        logger.info("PLACEHOLDER: Binding queue to RabbitMQ topic exchange", topic=topic)
