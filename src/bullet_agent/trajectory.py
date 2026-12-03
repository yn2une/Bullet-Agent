import time
from copy import deepcopy
class Event:
    def __init__(self,event_type:str,data:dict):
        self.event_type = event_type
        self.data = deepcopy(data)
        self.timestamp = time.time()

class Step:
    def __init__(self,run_id:str, step_id:int):
        self.run_id = run_id
        self.step_id = step_id
        self._events :list[Event]= []
    def append(self,event:Event):
        self._events.append(deepcopy(event))
    def get_events(self):  
        return deepcopy(self._events)
    def __len__(self):
        return len(self._events)

class Trajectory:
    def __init__(self,run_id:str):
        self.run_id = run_id
        self._steps :list[Step] = []
    def append(self,step:Step):
        if step.run_id != self.run_id:
            raise ValueError("Run ID does not match")
        self._steps.append(deepcopy(step))
    def get_steps(self):
        return deepcopy(self._steps)
    def __len__(self):
        return len(self._steps)