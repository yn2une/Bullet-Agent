# Bullet-Agent

**A lightweight, modular and research-oriented agent runtime.**

Bullet-Agent 是一个轻量级、模块化、面向科研实验的 Agent 执行框架，旨在为 LLM Agent 的行为分析、工具调用、经验提取、记忆机制及推理策略研究提供简单、透明、可扩展的实验基础设施。

Bullet-Agent 不依赖 LangChain、LangGraph 等第三方 Agent 框架，而是独立实现 Agent Loop、工具管理、状态管理、上下文记录与执行轨迹管理。

**Current Version: v0.1.0**

## 1. Features

- **Lightweight Runtime**：轻量级 Agent 执行引擎，减少不必要的抽象。
- **Modular Architecture**：Model、Loop、Tool 等核心组件解耦，支持独立扩展。
- **Native Tool Calling**：支持模型自主选择工具、多轮工具调用及单轮多工具执行。
- **Context Tracking**：记录每轮模型推理前的完整输入快照。
- **Trajectory Tracking**：记录模型响应、工具调用参数及工具执行结果。
- **Run Isolation**：每次任务独立维护运行状态和历史记录。
- **OpenAI-compatible API**：支持兼容 OpenAI Chat Completions 协议的模型服务。

## 2. Installation

环境要求：

- Python >= 3.10
- 支持 Tool Calling 的 OpenAI-compatible 模型 API

克隆仓库：

```bash
git clone https://github.com/yn2une/Bullet-Agent.git
cd Bullet-Agent
```

创建虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装项目：

```bash
pip install -e .
```

如需安装开发依赖：

```bash
pip install -e ".[dev]"
```

配置环境变量：

```bash
cp .env.example .env
```

修改 `.env`：

```env
TOKENPLAN_API_KEY="YOUR_API_KEY"
TOKENPLAN_BASE_URL="YOUR_BASE_URL"
TOKENPLAN_MODEL="YOUR_MODEL_NAME"
```

环境变量名称沿用当前示例代码中的命名，实际 Model 组件不绑定特定 API 服务商。

## 3. Quick Start

以下示例展示如何创建一个具有乘法工具的 Agent，并完成一次自主工具调用任务。

```python
import os
from dotenv import load_dotenv

from bullet_agent.model import Model
from bullet_agent.tool import Tool
from bullet_agent.loop import ToolCallingLoop
from bullet_agent.agent import Agent

load_dotenv()

# Initialize model
model = Model(
    api_key=os.environ["TOKENPLAN_API_KEY"],
    base_url=os.environ["TOKENPLAN_BASE_URL"],
    model_name=os.environ["TOKENPLAN_MODEL"],
)

# Define tool implementation
def multiply(a: int, b: int) -> int:
    return a * b

# Register tool schema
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

# Initialize agent
agent = Agent(
    model=model,
    loop=ToolCallingLoop(),
    tools=[multiply_tool],
)

# Execute task
run = agent.run(
    query="请使用乘法工具计算12345乘以67890",
    max_steps=5,
)

print(run.state.final_answer)
```

也可以直接运行仓库中的端到端测试：

```bash
python examples/test_agent.py
```

## 4. Architecture

### 4.1 Overall Architecture

```text
┌──────────────────────────────────────────────┐
│              Application Layer               │
│      Search Agent / Coding Agent / ...       │
├──────────────────────────────────────────────┤
│               Extension Layer                │
│     Memory / Experience / Hooks / Policy     │
├──────────────────────────────────────────────┤
│                 Core Layer                   │
│      Agent / Loop / Run / State / Events     │
├──────────────────────────────────────────────┤
│               Provider Layer                 │
│           Model Backend / Tools              │
└──────────────────────────────────────────────┘
```

当前版本主要实现 Core Layer 和 Provider Layer。Application Layer 与 Extension Layer 为后续扩展方向，尚未完整实现。

### 4.2 Core Components

```text
                     Agent
              ┌────────┼────────┐
              ▼        ▼        ▼
            Model     Loop   ToolRegistry
                       │
                       ▼
                      Run
           ┌───────────┼───────────┐
           ▼           ▼           ▼
         State   ContextHistory  Trajectory
                       │           │
                    Snapshot      Step
                                   │
                                 Event
```

| Component | Responsibility |
|---|---|
| Agent | 组织核心组件，提供统一任务执行入口 |
| Model | 封装模型推理接口 |
| Tool | 封装工具描述、参数 Schema 与实际执行函数 |
| ToolRegistry | 管理工具注册、查询及 Schema 获取 |
| Loop | 控制模型推理、工具执行及任务终止 |
| Run | 承载单次任务的运行数据 |
| State | 维护当前工作上下文及运行状态 |
| ContextHistory | 保存每轮模型推理的输入快照 |
| Trajectory | 保存完整的已记录执行轨迹 |
| Step | 组织一次模型推理及其引发的执行事件 |
| Event | 记录具体执行行为及其相关数据 |

### 4.3 Execution Flow

```text
User Query
    │
    ▼
Create Run
    │
    ▼
Save ContextSnapshot ◄──────────────┐
    │                               │
    ▼                               │
Model Inference                     │
    │                               │
    ▼                               │
Record Model Response               │
    │                               │
    ▼                               │
Tool Calls?                         │
    │                               │
    ├── Yes                         │
    │    ├── Execute Tools          │
    │    ├── Record Tool Events     │
    │    ├── Update Messages        │
    │    └── Save Step ─────────────┘
    │
    └── No
         ├── Save Final Answer
         ├── Save Step
         └── Return Run
```

Loop 同时受到最大推理轮数限制，避免任务无限执行。

## 5. Research-oriented Data Management

Bullet-Agent 的核心设计之一是将模型输入上下文与执行轨迹分开维护。

两类数据通过 `run_id` 和 `step_id` 建立对应关系。

### 5.1 State

State 保存当前任务的可变运行状态。

| Field | Description |
|---|---|
| messages | 当前模型工作上下文 |
| step_count | 已进入的推理轮数 |
| max_step | 最大推理轮数 |
| final_answer | 模型最终回答 |
| is_finished | 是否进入正常回答结束分支 |

获取运行结果：

```python
print(run.run_id)
print(run.state.messages)
print(run.state.step_count)
print(run.state.final_answer)
print(run.state.is_finished)
```

### 5.2 Context History

Context History 用于回答：

> What did the model see before making a decision?

每次调用模型前，Loop 创建一个 ContextSnapshot，保存本轮请求的完整 messages 和工具 schemas。

```python
snapshots = run.context_history.get_snapshots()

for snapshot in snapshots:
    print(snapshot.run_id)
    print(snapshot.step_id)
    print(snapshot.messages)
    print(snapshot.tools)
```

每个 ContextSnapshot 包含：

| Field | Description |
|---|---|
| run_id | 所属任务 ID |
| step_id | 对应推理轮次 |
| messages | 本轮推理前的完整消息上下文 |
| tools | 本轮提供给模型的工具 Schema |

ContextSnapshot 不包含本轮尚未生成的模型响应。

### 5.3 Trajectory

Trajectory 用于回答：

> What did the model do, and what happened afterward?

Trajectory 采用三级数据结构：

```text
Run
└── Trajectory
    ├── Step 1
    │   ├── Event: model_response
    │   ├── Event: tool_call
    │   └── Event: tool_result
    └── Step 2
        └── Event: model_response
```

一个 Step 对应一次模型推理及其引发的所有工具执行行为。

如果模型在一次推理中产生多个工具调用，这些调用及其结果均属于同一个 Step。

当前支持以下事件类型：

| Event Type | Description |
|---|---|
| model_response | 模型 API 返回的完整可观测响应 |
| tool_call | 工具名称、调用 ID 及输入参数 |
| tool_result | 工具名称、调用 ID 及实际返回结果 |

获取完整执行轨迹：

```python
for step in run.trajectory.get_steps():
    print(f"Step {step.step_id}")

    for event in step.get_events():
        print(event.event_type)
        print(event.timestamp)
        print(event.data)
```

### 5.4 Context-Trajectory Alignment

```text
Context History                 Trajectory

Snapshot 1 ─── Inference ───► Step 1
    │                           ├── Model Response
    │                           ├── Tool Call
    │                           └── Tool Result
    │                                  │
    ▼                                  ▼
Snapshot 2 ◄────────────── Updated Messages
    │
    └───────── Inference ───► Step 2
                                └── Model Response
```

通过对齐 ContextSnapshot 与 Step，可以分析模型在特定信息条件下产生的决策及其后续执行结果。

这一设计旨在支持：

- Agent Behavior Analysis
- Tool-use Policy Evaluation
- Trajectory-based Experience Extraction
- Memory and Experience Augmentation
- Agentic Reinforcement Learning Research
- Comparative Evaluation of Agent Execution Strategies

上述内容为框架预期支持的研究场景，并不代表当前版本已经实现对应的研究算法。

### 5.5 Historical Data Isolation

ContextHistory 和 Trajectory 通过深拷贝保存和读取历史数据，降低后续工作上下文修改对历史记录的影响。

当前历史记录在内存中维护，尚未提供内置持久化机制。

## 6. Extension Guide

### 6.1 Custom Tools

自定义工具只需要提供：

- Tool name
- Tool description
- JSON Schema
- Python callable

例如，接入搜索工具时，可以将已有的搜索函数封装为 Tool：

```python
search_tool = Tool(
    name="search",
    description="Search the web for relevant information.",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string"},
        },
        "required": ["query"],
    },
    func=search_function,
)
```

其中 `search_function` 需要由使用者自行实现。

将工具传入 Agent：

```python
agent = Agent(
    model=model,
    loop=ToolCallingLoop(),
    tools=[search_tool],
)
```

无需修改 Agent 或现有 Loop。

### 6.2 Custom Loops

Bullet-Agent 通过依赖注入组织 Loop。

自定义 Loop 应提供兼容的执行接口：

```python
class CustomLoop:
    def execute(
        self,
        model,
        registry,
        run,
    ) -> None:
        ...
```

然后替换默认 Loop：

```python
agent = Agent(
    model=model,
    loop=CustomLoop(),
    tools=tools,
)
```

自定义 Loop 应主动维护 State、ContextHistory 和 Trajectory，并遵循现有数据记录约定，以保证不同执行策略之间的实验数据具有可比性。

### 6.3 Custom Model Backends

Model 组件负责模型推理。

当前默认接口：

```python
model.generate(
    messages=messages,
    tools=tools,
)
```

自定义 Model Backend 应提供兼容接口，并返回能够被对应 Loop 解析的响应对象。

当前默认 ToolCallingLoop 使用 OpenAI Python SDK 的 ChatCompletion 响应结构。

## 7. Project Structure

```text
Bullet-Agent/
├── src/
│   └── bullet_agent/
│       ├── __init__.py
│       ├── agent.py
│       ├── model.py
│       ├── tool.py
│       ├── loop.py
│       ├── run.py
│       ├── state.py
│       ├── context.py
│       └── trajectory.py
├── examples/
│   ├── test_agent.py
│   ├── test_loop.py
│   ├── test_model.py
│   ├── test_state.py
│   ├── test_tool_call.py
│   └── test_tool_registry.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 8. Current Status & Roadmap

### v0.1.0 — Minimal Agent Runtime

- [x] OpenAI-compatible Model Backend
- [x] Tool abstraction and registration
- [x] Agent execution loop
- [x] Multi-turn tool calling
- [x] Run-level state management
- [x] Context History
- [x] Trajectory recording
- [x] Agent interface
- [x] End-to-end API integration test

### Planned — Runtime Reliability

- [ ] Tool execution error handling
- [ ] Model response validation
- [ ] Explicit termination status
- [ ] Failure trajectory recording
- [ ] Deterministic unit tests

### Planned — Research Infrastructure

- [ ] Context and trajectory serialization
- [ ] Experiment configuration management
- [ ] Batch task execution
- [ ] Experiment evaluation interfaces
- [ ] WebSearch integration

### Planned — Agent Extensions

- [ ] Pluggable memory mechanisms
- [ ] Experience extraction and retrieval
- [ ] Alternative agent loops
- [ ] Context management strategies

## 9. Current Limitations

Bullet-Agent v0.1.0 is an early-stage research prototype rather than a production-ready agent framework.

当前版本存在以下限制：

- 尚未完善模型 API 和工具执行异常处理。
- 尚未区分所有正常与异常终止原因。
- 异常中断时，当前 Step 可能无法完整保存。
- ContextHistory 和 Trajectory 尚未提供内置持久化功能。
- 工具目前采用同步、顺序执行方式。
- 不同模型服务商的 Tool Calling 协议兼容性需要独立验证。
- 尚未提供完整的自动化测试和实验评估体系。

正式开展批量实验前，建议优先完善异常处理、轨迹持久化及确定性测试。

## 10. Design Principles

- **Explicit over Implicit** — 显式优于隐式。
- **Composition over Inheritance** — 组合优于继承。
- **Observability by Design** — 将可观测性作为核心设计目标。
- **Research First** — 优先服务于科研实验需求。
- **Minimal Abstraction** — 仅在必要时引入抽象。
- **No Magic** — 避免难以理解和追踪的隐式行为。

---

Bullet-Agent aims to provide a transparent and extensible foundation for studying how agents observe, reason, act, and improve.
