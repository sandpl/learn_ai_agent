# AI Agent Demo Course

> 目标：用 Python 和 DeepSeek，从最小可运行 Agent 开始，逐步迭代到带工具、记忆、RAG、工作流、MCP、多 Agent 和简单产品界面的完整学习路径。

## 学习方式

每个 Demo 都放在独立目录中。新的 Demo 不直接修改旧目录，而是复制前一个 Demo 的核心代码，在新目录里继续演进。

```text
demo_01_chat_agent/
demo_02_structured_agent/
demo_03_tool_agent/
demo_04_file_agent/
demo_05_memory_agent/
demo_06_rag_agent/
demo_07_planning_agent/
demo_08_workflow_agent/
demo_09_mcp_agent/
demo_10_multi_agent/
demo_11_agent_product/
```

这样做的好处是：

- 每一步都有一个可运行版本，方便回看和对比。
- 每个 Demo 只新增一层核心能力，避免一次性堆太多概念。
- 后续 Demo 可以复用前面的模型调用、配置、工具封装和测试方式。
- 任何一步出问题，都可以回退到上一个稳定 Demo。

## 推荐基础结构

每个 Demo 目录都尽量保持相似结构：

```text
demo_xx_name/
  README.md
  pyproject.toml
  .env.example
  src/
    main.py
    agent/
      llm.py
      prompts.py
      types.py
  tests/
```

从 `demo_02` 开始，可以逐步增加：

```text
src/
  tools/
  memory/
  retrieval/
  workflow/
  evals/
```

## 技术选择

### 后端语言

使用 Python。

推荐先用轻量依赖，等 Demo 复杂后再引入框架：

- `httpx`：调用 DeepSeek API。
- `pydantic`：定义结构化输入输出和工具参数。
- `python-dotenv`：读取 `.env`。
- `pytest`：测试。
- `rich`：命令行输出更清晰。
- `typer`：后续做 CLI。

### 大模型

统一使用 DeepSeek。

建议从第一天开始把模型调用封装成独立模块：

```text
src/agent/llm.py
```

不要在业务逻辑里到处直接写 API 请求。这样后面要切模型、加重试、加日志、加 token 统计时，不需要大改。

### 前端策略

前 7 个 Demo 不急着做前端，优先用命令行跑通 Agent 核心能力。

从 `demo_11_agent_product` 开始再考虑前端。到时候根据产品形态推荐：

- 简单管理界面：FastAPI + Jinja2 / HTMX。
- 聊天式产品：FastAPI + React / Next.js。
- 内部工具：FastAPI + Streamlit。

如果目标是学习 Agent 工程本身，前端不要太早进入，否则会稀释注意力。

## Demo 01: 最小聊天 Agent

目录：

```text
demo_01_chat_agent/
```

目标：

实现一个最小命令行 Agent，用户输入一句话，程序调用 DeepSeek 返回回答。

新增能力：

- `.env` 配置 DeepSeek API Key。
- 封装 `DeepSeekClient`。
- 命令行循环输入。
- 基础 system prompt。

学习重点：

- LLM API 调用流程。
- prompt 的角色分工。
- temperature、max tokens 等基础参数。
- 如何把模型调用和应用逻辑分离。

验收标准：

- 可以运行 `python -m src.main`。
- 输入问题后能得到 DeepSeek 回复。
- API Key 不写进代码，只从环境变量读取。

## Demo 02: 结构化输出 Agent

目录：

```text
demo_02_structured_agent/
```

从 `demo_01_chat_agent` 复制代码后继续改。

目标：

让 Agent 不只是输出自然语言，而是能输出稳定 JSON。

新增能力：

- 定义 Pydantic schema。
- 让模型输出固定结构。
- 对模型输出做 JSON 解析和校验。
- 失败时要求模型重试修复格式。

示例任务：

```text
用户输入一段想法，Agent 输出：
- summary
- action_items
- risks
- next_step
```

学习重点：

- 结构化输出。
- schema 约束。
- 模型输出不稳定时的修复策略。
- 为什么 Agent 工程不能只依赖“看起来对”的自然语言。

验收标准：

- 对 5 个不同输入都能稳定返回合法 JSON。
- JSON 字段齐全。
- 格式错误时有一次自动修复流程。

## Demo 03: 工具调用 Agent

目录：

```text
demo_03_tool_agent/
```

从 `demo_02_structured_agent` 复制代码后继续改。

目标：

让 Agent 学会调用本地工具。

新增能力：

- 定义 tool schema。
- 实现工具注册表。
- 让模型决定调用哪个工具。
- 执行工具后，把结果交回模型生成最终回答。

第一批工具：

```text
get_current_time()
calculate(expression)
generate_slug(text)
```

学习重点：

- function calling / tool calling 的本质。
- 工具参数校验。
- 工具结果如何进入上下文。
- 工具调用失败时怎么返回错误。

验收标准：

- 用户问时间时调用 `get_current_time`。
- 用户要求计算时调用 `calculate`。
- 工具参数非法时，不让程序崩溃。

## Demo 04: 本地文件助手 Agent

目录：

```text
demo_04_file_agent/
```

从 `demo_03_tool_agent` 复制代码后继续改。

目标：

让 Agent 能读写一个受限工作目录里的 Markdown 文件。

新增能力：

- 文件读取工具。
- 文件写入工具。
- 文件列表工具。
- 路径安全检查。
- workspace 目录隔离。

工具：

```text
list_files(path)
read_file(path)
write_file(path, content)
append_file(path, content)
```

示例任务：

```text
帮我读取 workspace/idea.md，总结成 5 条行动项。
帮我创建 workspace/todo.md。
帮我把这段内容追加到 workspace/notes.md。
```

学习重点：

- Agent 调用有副作用工具时的权限边界。
- 路径穿越风险。
- 文件操作的确认机制。
- 工具执行日志。

验收标准：

- Agent 只能访问 Demo 目录下的 `workspace/`。
- 不能读取 `../` 外部路径。
- 写文件前能清晰展示要写入的路径和内容摘要。

## Demo 05: 短期记忆 Agent

目录：

```text
demo_05_memory_agent/
```

从 `demo_04_file_agent` 复制代码后继续改。

目标：

让 Agent 支持多轮对话，并能保存会话历史。

新增能力：

- conversation session。
- SQLite 保存消息历史。
- 最近 N 轮上下文加载。
- 会话列表和恢复。

学习重点：

- memory 和 context window 的区别。
- 为什么不能无限塞历史消息。
- 摘要式记忆 vs 原文记忆。
- SQLite 在本地 Agent 中的作用。

验收标准：

- 关闭程序后重新打开，能恢复某个会话。
- Agent 能记住当前会话里之前说过的信息。
- 上下文长度有上限，不会无限增长。

## Demo 06: RAG 知识库 Agent

目录：

```text
demo_06_rag_agent/
```

从 `demo_05_memory_agent` 复制代码后继续改。

目标：

让 Agent 基于本地文档回答问题，并给出来源。

新增能力：

- 文档加载。
- 文档切片。
- embedding。
- 向量检索。
- 基于检索结果回答。
- 引用来源。

推荐先用轻量方案：

```text
本地 Markdown -> chunk -> embedding -> SQLite/Chroma/LanceDB
```

具体向量库可以到实现时再选。早期推荐优先简单可控。

学习重点：

- RAG 解决什么问题，不解决什么问题。
- chunk size 和 overlap。
- top-k 检索。
- 检索结果不足时如何拒答。
- 引用来源如何降低幻觉。

验收标准：

- 能导入 `knowledge/` 下的 Markdown。
- 问题只基于知识库回答。
- 回答中带来源文件名。
- 找不到依据时明确说不知道。

## Demo 07: 任务规划 Agent

目录：

```text
demo_07_planning_agent/
```

从 `demo_06_rag_agent` 复制代码后继续改。

目标：

让 Agent 能把一个复杂任务拆成步骤，并逐步执行。

新增能力：

- planner。
- executor。
- step 状态。
- observe 结果。
- revise plan。
- 最大步数限制。

示例任务：

```text
请基于 knowledge/ 里的资料，帮我生成一份 AI Agent 入门学习计划，并保存到 workspace/learning_plan.md。
```

学习重点：

- plan-act-observe 循环。
- 如何防止无限循环。
- 什么时候让模型规划，什么时候用代码控制流程。
- 中间状态如何持久化。

验收标准：

- Agent 会先输出计划。
- 每一步执行都有状态记录。
- 失败步骤能显示原因。
- 最终产物能写入文件。

## Demo 08: 工作流 Agent

目录：

```text
demo_08_workflow_agent/
```

从 `demo_07_planning_agent` 复制代码后继续改。

目标：

把自由规划的 Agent 收敛成稳定工作流。

新增能力：

- 明确的状态机。
- 固定节点。
- 节点间传递结构化状态。
- 每个节点可测试。

示例工作流：

```text
输入主题
-> 检索资料
-> 生成大纲
-> 写初稿
-> 自检
-> 保存 Markdown
```

学习重点：

- Agent 和 workflow 的边界。
- 为什么生产系统通常需要可控流程。
- 每个节点的输入输出契约。
- 如何做节点级测试。

可选框架：

- 先手写状态机。
- 后续如果复杂，再考虑 LangGraph。

验收标准：

- 同一个输入多次运行，流程步骤稳定。
- 任一节点失败时能停在明确状态。
- 可以单独测试大纲节点、写作节点、自检节点。

## Demo 09: MCP Agent

目录：

```text
demo_09_mcp_agent/
```

从 `demo_08_workflow_agent` 复制代码后继续改。

目标：

理解 Agent 如何通过 MCP 接入外部工具生态。

新增能力：

- 写一个最小 MCP server。
- 暴露本地工具。
- Agent 通过 MCP client 调用工具。
- 工具权限和错误处理。

第一批 MCP 工具：

```text
search_notes(query)
create_note(title, content)
list_tasks()
create_task(title)
```

学习重点：

- MCP server / client。
- 工具 schema。
- stdio transport。
- 工具边界和安全风险。
- 为什么 MCP 适合做工具生态，而不是业务逻辑本身。

验收标准：

- MCP server 可以独立启动。
- Agent 可以通过 MCP 调用至少 2 个工具。
- MCP 工具失败时，Agent 能解释失败原因。

## Demo 10: 多 Agent 协作

目录：

```text
demo_10_multi_agent/
```

从 `demo_09_mcp_agent` 复制代码后继续改。

目标：

在已有工具、记忆、RAG、工作流基础上，再引入多 Agent。

新增角色：

```text
ResearchAgent: 检索资料和整理证据。
WriterAgent: 生成正文。
ReviewerAgent: 检查事实、结构和遗漏。
EditorAgent: 根据审稿意见修改。
```

学习重点：

- 多 Agent 不是多个模型互相聊天。
- 每个 Agent 必须有清晰职责和输入输出。
- handoff。
- reviewer 模式。
- 成本和延迟控制。

验收标准：

- 每个 Agent 的产物可以单独查看。
- Reviewer 能指出具体问题，而不是泛泛评价。
- Editor 能根据 Reviewer 的意见更新最终文档。

## Demo 11: Agent 产品原型

目录：

```text
demo_11_agent_product/
```

从 `demo_10_multi_agent` 复制代码后继续改。

目标：

把前面的能力包装成一个可使用的小产品。

推荐产品形态：

```text
个人研究报告助手
```

用户输入主题，系统完成：

```text
1. 检索本地知识库
2. 拆解研究问题
3. 生成大纲
4. 写报告
5. 自检
6. 输出 Markdown
```

后端：

```text
FastAPI
SQLite
DeepSeek
```

前端选择：

- 如果只想快速可用：Streamlit。
- 如果想学习产品化：Next.js + FastAPI。
- 如果想做内部工具：HTMX + FastAPI。

学习重点：

- API 设计。
- 长任务进度展示。
- 前端如何展示 Agent 中间步骤。
- 用户确认机制。
- 任务历史。

验收标准：

- 可以从 Web 页面提交任务。
- 可以看到每一步执行状态。
- 可以查看最终报告。
- 可以查看历史任务。

## 建议里程碑

### 第 1 阶段：Agent 基础

范围：

```text
Demo 01 - Demo 04
```

目标：

掌握模型调用、结构化输出、工具调用和本地文件操作。

完成后你应该能回答：

- Agent 和普通聊天机器人有什么区别？
- 工具调用是怎么发生的？
- 为什么工具需要 schema？
- 有副作用的工具为什么要限制权限？

### 第 2 阶段：上下文和知识

范围：

```text
Demo 05 - Demo 06
```

目标：

掌握记忆、会话、RAG 和引用来源。

完成后你应该能回答：

- memory、history、RAG 分别解决什么问题？
- 为什么不能把所有文档都塞进 prompt？
- RAG 为什么仍然会答错？
- 如何判断回答有没有依据？

### 第 3 阶段：执行系统

范围：

```text
Demo 07 - Demo 08
```

目标：

掌握规划、执行循环、状态机和工作流。

完成后你应该能回答：

- 什么时候应该让模型自由规划？
- 什么时候应该用代码固定流程？
- 如何避免 Agent 无限循环？
- 如何让每一步都可观察、可测试？

### 第 4 阶段：生态和协作

范围：

```text
Demo 09 - Demo 10
```

目标：

掌握 MCP 和多 Agent 协作。

完成后你应该能回答：

- MCP 解决的核心问题是什么？
- 多 Agent 的职责边界怎么设计？
- reviewer agent 如何真正发挥价值？
- 多 Agent 的成本和复杂度从哪里来？

### 第 5 阶段：产品化

范围：

```text
Demo 11
```

目标：

把 Agent 能力包装成一个能被真实使用的小产品。

完成后你应该能回答：

- Agent 产品和传统 CRUD 产品有什么不同？
- 如何展示 Agent 的中间过程？
- 哪些操作必须让用户确认？
- 如何记录任务历史和失败原因？

## 每个 Demo 的 README 模板

每个 Demo 目录都建议放一个 `README.md`，结构如下：

````markdown
# Demo XX: Name

## Goal

这一版新增什么能力。

## Based On

从哪个 Demo 复制而来。

## New Concepts

- 概念 1
- 概念 2
- 概念 3

## How To Run

```bash
cp .env.example .env
python -m src.main
```

## Example Prompts

```text
示例输入 1
示例输入 2
```

## Acceptance Criteria

- [ ] 标准 1
- [ ] 标准 2
- [ ] 标准 3

## Notes

记录本 Demo 里踩到的坑和理解。
````

## 通用开发约定

### 环境变量

每个 Demo 都使用 `.env.example` 声明需要的配置：

```text
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=
DEEPSEEK_MODEL=
```

真实 `.env` 不提交。

### 测试策略

每个 Demo 至少保留三类测试：

- 纯函数测试：例如路径校验、chunk 切分。
- 工具测试：例如 read/write/list file。
- Agent 边界测试：例如模型返回非法 JSON 时能修复或报错。

不要一开始追求完整测试覆盖率。优先测试那些不该交给模型自由发挥的确定性逻辑。

### 日志策略

从 `demo_03` 开始记录关键事件：

```text
user_input
model_response
tool_call
tool_result
error
final_answer
```

日志先写到本地文件即可，后面再考虑结构化日志。

### 安全边界

涉及文件、命令、网络、数据库时，默认都要设边界：

- 文件工具只能访问指定 workspace。
- 写操作要记录日志。
- 删除操作早期不要开放。
- Shell 执行工具不要太早做。
- 外部 API 调用要有 timeout。

## 推荐学习节奏

如果每周投入 4 到 6 小时：

```text
第 1 周：Demo 01, Demo 02
第 2 周：Demo 03
第 3 周：Demo 04
第 4 周：Demo 05
第 5-6 周：Demo 06
第 7 周：Demo 07
第 8 周：Demo 08
第 9 周：Demo 09
第 10 周：Demo 10
第 11-12 周：Demo 11
```

如果你时间更紧，就优先完成：

```text
Demo 01 -> Demo 03 -> Demo 04 -> Demo 06 -> Demo 08 -> Demo 11
```

这条最短路径可以覆盖 Agent 开发的主干能力。

## 最终你会得到什么

完成这套 Demo 后，这个仓库会变成一条完整演进线：

```text
聊天 Agent
-> 结构化 Agent
-> 工具 Agent
-> 文件助手
-> 记忆 Agent
-> RAG Agent
-> 规划 Agent
-> 工作流 Agent
-> MCP Agent
-> 多 Agent
-> 产品原型
```

更重要的是，你会知道每一层能力为什么出现、解决什么问题、带来什么复杂度，而不是只会照着框架写样例。
