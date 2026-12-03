import os
from pprint import pprint
from dotenv import load_dotenv

from bullet_agent.model import Model
from bullet_agent.tool import Tool, ToolRegistry
from bullet_agent.run import Run
from bullet_agent.loop import ToolCallingLoop


# 1. 初始化 Model
load_dotenv()

model = Model(
    api_key=os.environ["TOKENPLAN_API_KEY"],
    base_url=os.environ["TOKENPLAN_BASE_URL"],
    model_name=os.environ["TOKENPLAN_MODEL"],
)


# 2. 定义工具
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


# 3. 初始化工具注册表
registry = ToolRegistry()
registry.register(multiply_tool)


# 4. 创建 Run
run = Run(10)

run.state.messages.append({
    "role": "user",
    "content": "计算12345乘以67890",
})


# 5. 执行 Loop
loop = ToolCallingLoop()
loop.execute(model, registry, run)


# 6. 检查 State
assert run.state.step_count == 1
print("[PASS] State")


# 7. 检查 ContextHistory
assert len(run.context_history) == 1

snapshot = run.context_history.get_snapshots()[0]

assert snapshot.run_id == run.run_id
assert snapshot.step_id == 1
assert snapshot.messages == run.state.messages
assert snapshot.tools == registry.get_schemas()

print("[PASS] ContextHistory")


# 8. 检查 Trajectory
assert len(run.trajectory) == 1

step = run.trajectory.get_steps()[0]

assert step.run_id == run.run_id
assert step.step_id == 1
assert len(step) == 1

event = step.get_events()[0]

assert event.event_type == "model_response"
assert isinstance(event.data, dict)
assert "choices" in event.data

print("[PASS] Trajectory")


# 9. 打印上下文快照
print("\n========== ContextSnapshot ==========")

pprint({
    "run_id": snapshot.run_id,
    "step_id": snapshot.step_id,
    "messages": snapshot.messages,
    "tools": snapshot.tools,
})


# 10. 打印模型响应
print("\n========== Model Response ==========")

pprint(event.data)


# 11. 查看模型的工具调用决策
message = event.data["choices"][0]["message"]

print("\n========== Tool Calls ==========")

pprint(message.get("tool_calls"))

print("\nAll tests passed!")