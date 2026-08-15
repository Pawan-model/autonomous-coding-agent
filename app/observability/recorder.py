import time

from app.observability.events import AgentEvent


class EventRecorder:
    def __init__(self):
        self.events = []
        self.active_events = {}

    def start_event(self, name: str):
        self.active_events[name] = time.time()

    def finish_event(
        self,
        name: str,
        success: bool,
        metadata: dict | None = None
    ):
        if name not in self.active_events:
            raise ValueError(f"Event '{name}' was never started.")

        start_time = self.active_events.pop(name)
        end_time = time.time()
        duration = end_time - start_time

        event = AgentEvent(
            name=name,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            success=success,
            metadata=metadata or {}
        )

        self.events.append(event)

        return event