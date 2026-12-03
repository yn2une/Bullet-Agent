import os
from pprint import pprint
from dotenv import load_dotenv

from bullet_agent.model import Model
from bullet_agent.tool import Tool
from bullet_agent.loop import ToolCallingLoop
from bullet_agent.agent import Agent


# ==============================
# 1. 初始化 Model
# ==============================

load_dotenv()

model = Model(
    api_key=os.environ["TOKENPLAN_API_KEY"],
    base_url=os.environ["TOKENPLAN_BASE_URL"],
    model_name=os.environ["TOKENPLAN_MODEL"],
)


# ==============================
# 2. 创建工具
# ==============================

def multiply(a: int, b: int) -> int:
    return a * b


multiply_tool = Tool(
    name="multiply",
    description="Multiply two integers.",
    parameters={
        "type": "object",
        "properties": {
            "a": {"type": "integer"},
            "b": {"type": "integer"},
        },
        "required": ["a", "b"],
    },
    func=multiply,
)


# ==============================
# 3. 创建 Agent
# ==============================

agent = Agent(
    model=model,
    loop=ToolCallingLoop(),
    tools=[multiply_tool],
)


# ==============================
# 4. 执行任务
# ==============================

run = agent.run(
    query="请使用乘法工具计算12345乘以67890",
    max_steps=5,
)


# ==============================
# 5. 打印运行状态
# ==============================

print("\n========== State ==========")

print("Run ID:", run.run_id)
print("Step Count:", run.state.step_count)
print("Is Finished:", run.state.is_finished)
print("Final Answer:", run.state.final_answer)


# ==============================
# 6. 打印完整工作上下文
# ==============================

print("\n========== Messages ==========")

pprint(run.state.messages)


# ==============================
# 7. 打印 ContextHistory
# ==============================

print("\n========== ContextHistory ==========")

for snapshot in run.context_history.get_snapshots():

    print(f"\n--- Snapshot {snapshot.step_id} ---")

    pprint(snapshot.messages)
    pprint(snapshot.tools)


# ==============================
# 8. 打印 Trajectory
# ==============================

print("\n========== Trajectory ==========")

for step in run.trajectory.get_steps():

    print(f"\n--- Step {step.step_id} ---")

    for event in step.get_events():

        print(f"\nEvent: {event.event_type}")
        pprint(event.data)


# ==============================
# 9. 检查运行结果
# ==============================

assert run.state.is_finished
assert run.state.final_answer is not None

assert len(run.context_history) == run.state.step_count
assert len(run.trajectory) == run.state.step_count

events = [
    event
    for step in run.trajectory.get_steps()
    for event in step.get_events()
]

tool_results = [
    event
    for event in events
    if event.event_type == "tool_result"
]

assert len(tool_results) >= 1, "Model did not execute a tool"

assert any(
    event.data["name"] == "multiply"
    and event.data["result"] == 838102050
    for event in tool_results
)

print("\n[PASS] Agent execution")
print("[PASS] ContextHistory")
print("[PASS] Trajectory")
print("[PASS] Tool execution")

print("\nAll tests passed!")