from typing import Callable, Dict, Any
from enum import Enum


class EventEmitter:
    """Generic event emitter for publish-subscribe pattern."""

    def __init__(self):
        self.event_listeners: Dict[Enum, list[Callable]] = {}

    def subscribe(self, event: Enum, callback: Callable[[Dict[str, Any]], None]) -> None:
        """
        Subscribe to an event.
        
        Args:
            event: The event to subscribe to
            callback: Function to call when event is emitted (receives event data dict)
        """
        if event not in self.event_listeners:
            self.event_listeners[event] = []
        self.event_listeners[event].append(callback)

    def unsubscribe(self, event: Enum, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Unsubscribe from an event."""
        if event in self.event_listeners and callback in self.event_listeners[event]:
            self.event_listeners[event].remove(callback)

    def emit(self, event: Enum, data: Dict[str, Any]) -> None:
        """Emit an event to all subscribers."""
        if event in self.event_listeners:
            for callback in self.event_listeners[event]:
                callback(data)
