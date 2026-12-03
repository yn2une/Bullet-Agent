from copy import deepcopy
class ContextSnapshot:
    def __init__(self,
    run_id : str,
    step_id : int,
    messages:list[dict],
    tools: list[dict] | None):
        self.run_id = run_id
        self.step_id = step_id
        self.messages = deepcopy(messages)
        self.tools = deepcopy(tools)
class ContextHistory:
    def __init__(self):
        self._snapshots = []
    
    def append(self,snapshot: ContextSnapshot):
        self._snapshots.append(deepcopy(snapshot))

    def get_snapshots(self):
        return deepcopy(self._snapshots)
    
    def __len__(self):
        return len(self._snapshots)