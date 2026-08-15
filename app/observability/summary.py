from app.observability.events import AgentEvent

class ObservabilitySummary:
    def generate(self,events:list[AgentEvent])->dict:
        total_events=len(events)
        total_duration=0
        successful_events=0
        event_durations={}
        for event in events:

            if event.success:
                successful_events+=1

            total_duration+=event.duration

            if event.name not in event_durations:
                event_durations[event.name]=0

            event_durations[event.name]+=event.duration

        failed_events=total_events-successful_events

        return {
            "total_events": total_events,
            "successful_events": successful_events,
            "failed_events": failed_events,
            "total_duration": total_duration,
            "event_durations": event_durations
        }
        
