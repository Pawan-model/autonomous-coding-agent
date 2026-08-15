class AgentEvent():
    def __init__(self,name:str,start_time:float,end_time:float,duration:float,success:bool,metadata:dict):
        self.name = name
        self.start_time=start_time
        self.end_time=end_time
        self.duration=duration
        self.success=success
        self.metadata=metadata
        
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "success": self.success,
            "metadata": self.metadata
        }