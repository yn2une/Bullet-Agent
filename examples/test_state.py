from bullet_agent.state import State
state1 = State(5)
state2 = State(10)
state1.messages.append({"role":"user","message":"hello"})
assert state2.messages == []
state1.step_count +=1
assert state2.step_count == 0