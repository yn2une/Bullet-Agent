'''
Agent 只需要负责两件事：
初始化时，组织 Model、Loop 和 ToolRegistry。
每次调用 run() 时，创建独立的 Run，初始化用户消息，交给 Loop 执行，最后返回 Run。
Agent
├── Model
├── Loop
└── ToolRegistry
       ├── Tool A
       └── Tool B

agent.run(query)
       │
       ▼
    创建 Run
       ├── State
       ├── ContextHistory
       └── Trajectory
       │
       ▼
    Loop.execute(model, registry, run)
       │
       ▼
    返回 Run
'''
from bullet_agent.model import Model
from bullet_agent.tool import Tool, ToolRegistry
from bullet_agent.loop import ToolCallingLoop
from bullet_agent.run import Run


class Agent:
    def __init__(
        self,
        model: Model,
        loop: ToolCallingLoop,
        tools: list[Tool] | None = None,
    ):
        self.model = model
        self.loop = loop
        self.registry = ToolRegistry()

        if tools is not None:
            for tool in tools:
                self.registry.register(tool)

    def run(
        self,
        query: str,
        max_steps: int = 10,
    ) -> Run:

        run = Run(max_steps)

        run.state.messages.append({
            "role": "user",
            "content": query,
        })

        self.loop.execute(
            model=self.model,
            registry=self.registry,
            run=run,
        )

        return run