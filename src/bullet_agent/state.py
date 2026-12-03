class State:
    def __init__(self,max_step:int):
        self.messages: list[dict] = [] 
        self.step_count = 0
        self.max_step = max_step
        self.final_answer: str | None = None 
        self.is_finished : bool = False