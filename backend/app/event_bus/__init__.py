from uuid import UUID
import asyncio
from app.event_bus.registry import EventRegistry
from app.event_bus.dispatcher import EventDispatcher
from app.event_bus.adapters import InProcessEventBus, ConcreteEvent
from app.core.logging.logger import logger

# Expose singleton instances of the Event Bus
event_registry = EventRegistry()
event_dispatcher = EventDispatcher(event_registry)
event_bus = InProcessEventBus(event_registry, event_dispatcher)

async def handle_patient_critical_event(event) -> None:
    """
    Subscribed event handler that runs when a critical patient event is published.
    Triggers an on-demand real-time readmission risk inference.
    """
    payload = event.payload
    patient_id_str = payload.get("patient_id")
    if not patient_id_str:
        logger.warning("Event payload missing patient_id, skipping inference", topic=event.topic)
        return
        
    try:
        patient_id = UUID(patient_id_str)
    except ValueError:
        logger.warning("Event payload patient_id is not a valid UUID", patient_id=patient_id_str)
        return

    logger.info("Real-time clinical event received. Running prediction.", patient_id=str(patient_id), topic=event.topic)
    
    # Import locally to avoid circular dependencies
    from app.dependencies.db_session import AsyncSessionLocal
    from app.ai.pipeline.inference import InferenceEngine
    
    # Create an independent database session for background task prediction
    async with AsyncSessionLocal() as session:
        try:
            inference_engine = InferenceEngine(session)
            await inference_engine.predict_patient_risk(patient_id)
            
            # Auto-trigger clinical decision recommendations support
            from app.services.clinical_decision_service import ClinicalDecisionService
            decision_service = ClinicalDecisionService(session)
            await decision_service.generate_recommendations(patient_id)
            
            await session.commit()
            logger.info("Real-time prediction and recommendations successfully saved in background", patient_id=str(patient_id))
        except Exception as e:
            await session.rollback()
            logger.error("Failed executing background real-time prediction / CDSIE", patient_id=str(patient_id), error=str(e))

# Register the callback listener on the event bus
# This integrates our Inference Engine directly into the Event Intelligence Layer
event_registry.register("clinical.events", handle_patient_critical_event)
logger.info("Clinical event listener subscribed to topic 'clinical.events'")
