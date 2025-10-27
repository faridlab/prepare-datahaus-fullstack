"""
Event publisher application service.

This module contains the event publisher for domain events.
"""
from __future__ import annotations

from typing import Protocol


class EventPublisher(Protocol):
    """Protocol for event publishing services."""

    async def publish(self, event: object) -> None:
        """Publish a domain event."""
        ...


class LoggingEventPublisher:
    """
    Event publisher that logs events.

    This is a simple implementation that logs domain events
    for debugging and development purposes.
    """

    def __init__(self) -> None:
        """Initialize the logging event publisher."""
        import structlog

        self._logger = structlog.get_logger(__name__)

    async def publish(self, event: object) -> None:
        """
        Publish a domain event by logging it.

        Args:
            event: The domain event to publish
        """
        event_data = {
            "event_type": event.__class__.__name__,
            "data": getattr(event, "to_dict", lambda: vars(event))(),
        }

        self._logger.info("Domain event published", **event_data)


class CeleryEventPublisher:
    """
    Event publisher that uses Celery for asynchronous event handling.

    This implementation publishes events to Celery tasks for
    asynchronous processing.
    """

    def __init__(self) -> None:
        """Initialize the Celery event publisher."""
        import structlog

        self._logger = structlog.get_logger(__name__)

    async def publish(self, event: object) -> None:
        """
        Publish a domain event to Celery.

        Args:
            event: The domain event to publish
        """
        try:
            from ..messaging.tasks import handle_domain_event

            # Convert event to serializable format
            event_data = {
                "event_type": event.__class__.__name__,
                "data": getattr(event, "to_dict", lambda: vars(event))(),
            }

            # Send to Celery for asynchronous processing
            handle_domain_event.delay(event_data)

            self._logger.info("Event published to Celery", event_type=event.__class__.__name__)

        except Exception as e:
            self._logger.error("Failed to publish event to Celery", error=str(e))
            # Fallback to logging
            await LoggingEventPublisher().publish(event)