import uuid

from bullet_agent.state import State
from bullet_agent.context import ContextHistory
from bullet_agent.trajectory import Trajectory
class Run:
    def __init__(self,max_steps:int):
        self.run_id = str(uuid.uuid4())
        self.state = State(max_steps)
        self.context_history = ContextHistory()
        self.trajectory = Trajectory(self.run_id)  

