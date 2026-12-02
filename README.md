## 核心架构
```text
┌─────────────────────────────────────────────┐
│              Application Layer              │
│     Search Agent / Coding Agent / ...       │
├─────────────────────────────────────────────┤
│               Extension Layer               │
│     Memory / Experience / Hooks / Policy    │
├─────────────────────────────────────────────┤
│                 Core Layer                  │
│     Agent Loop / State / Context / Events   │
├─────────────────────────────────────────────┤
│               Provider Layer                │
│     LLM Backend / Tools / Environment       │
└─────────────────────────────────────────────┘
```
### Core Layer

```text
Agent
├── LLM
├── Loop
├── Tools
├── Memory
├── Context History
│   ├── Context 0
│   ├── Context 1
│   └── Context 2
│
└── Trajectory
    ├── Step 0
    │   ├── Model Response
    │   ├── Tool Call(Event)
    │   └── Tool Result
    ├── Step 1
    │   └── ...(Events)
    └── Step 2
        └── Final Response
```
## 开发计划
| 顺序 | 开发任务 | 完成内容 |
|---|---|---|
| 01 | 初始化 Python 项目 | Package、依赖管理 |
| 02 | 接入 Model | API 调用、对象封装 |
| 03 | 实现 Tool | 函数注册、JSON Schema |
| 04 | 实现基础数据结构 | Run、Step、Event、Context Snapshot |
| 05 | 实现 Loop | 控制流、工具调用协议 |
| 06 | 实现 Agent | 对象组合、生命周期管理 |
| 07 | 测试与数据保存 | 单元测试、序列化 |
| 08 | 接入 Search Tool | HTTP 请求、真实环境交互 |
## 设计原则
- Explicit over Implicit：显式优于隐式。
- Composition over Inheritance：组合优于继承。
- Observability by Design：刻意保证可观测性。
- Research First：科研价值优先。
- Minimal Abstraction：只在非常必要时引入抽象。
- No Magic：尽量避免难以追踪的隐式行为。
## 关键问题
1. context 和 trajectory 分开维护
Context History负责回答模型在第i轮时看到了什么 Trajectory负责回答模型在第i轮干了什么
2. 数据粒度
假设一次 LLM 调用同时产生了三个工具调用，则这三次合在一起叫一个step，每一次具体调用叫做一个event


