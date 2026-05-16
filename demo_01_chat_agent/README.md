# Demo 01: 最小聊天 Agent

这个 Demo 实现了一个最小可运行的 AI Agent：命令行读取用户输入，调用 DeepSeek Chat Completions API，然后把模型回复打印出来。

这一版刻意保持简单，不引入第三方依赖，只使用 Python 标准库。重点不是做复杂功能，而是把 Agent 的最小骨架跑通：

```text
用户输入 -> 构造 messages -> 请求 DeepSeek -> 解析 assistant 回复 -> 输出到命令行
```

## Goal

- 从 `.env` 或系统环境变量读取 DeepSeek 配置。
- 通过 OpenAI-compatible 格式请求 DeepSeek。
- 在进程内维护一段短期对话历史。
- API Key 不写进代码。
- 为配置读取和 API 客户端保留单元测试。

## Key Files

```text
src/main.py             命令行入口，负责对话循环
src/agent/config.py     读取 .env 和环境变量
src/agent/llm.py        DeepSeek API 客户端
src/agent/prompts.py    system prompt
tests/test_config.py    配置读取测试
tests/test_llm.py       LLM 客户端测试
```

## Key Implementation

### 1. 配置加载

配置逻辑在 `src/agent/config.py`。

当前支持三个配置项：

```text
DEEPSEEK_API_KEY   必填
DEEPSEEK_BASE_URL  可选，默认 https://api.deepseek.com
DEEPSEEK_MODEL     可选，默认 deepseek-v4-flash
```

配置来源有两个：

- `.env`
- 系统环境变量

系统环境变量优先级更高。这样本地开发可以用 `.env`，部署或 CI 环境可以直接注入环境变量。

如果缺少 `DEEPSEEK_API_KEY`，程序不会继续请求 API，而是输出明确错误：

```text
Config error: DEEPSEEK_API_KEY is required. Set it in .env or the environment.
```

### 2. 消息结构

消息结构定义在 `src/agent/llm.py`：

```python
@dataclass(frozen=True)
class ChatMessage:
    role: Role
    content: str
```

`role` 目前限制为：

```text
system
user
assistant
```

这三个 `role` 代表一段对话里不同消息的身份。它们不是权限等级，而是告诉模型“这句话是谁说的、应该如何被理解”。

`system` 表示系统指令。它通常放在 messages 的第一条，用来定义模型的行为边界、回答风格和任务角色。例如本 Demo 里通过 `SYSTEM_PROMPT` 告诉模型：你是一个简洁的 AI Agent 学习助手，回答要清楚，不要编造事实。

`user` 表示用户输入。命令行里你每输入一次内容，程序就会把它包装成一条 `user` message，追加到对话历史里。

`assistant` 表示模型之前的回复。每次 DeepSeek 返回答案后，程序会把这条答案保存成 `assistant` message。下一轮请求时，这些历史回复会一起发给模型，让模型知道前面聊过什么。

一个最小对话历史大概长这样：

```json
[
  {"role": "system", "content": "You are a concise AI Agent learning assistant."},
  {"role": "user", "content": "什么是 AI Agent？"},
  {"role": "assistant", "content": "AI Agent 是能理解目标并调用工具完成任务的系统。"},
  {"role": "user", "content": "它和普通聊天机器人有什么区别？"}
]
```

真实请求时，每一轮都会把当前需要的对话历史作为 `messages` 发给模型。

假设用户第一轮输入：

```text
什么是 AI Agent？
```

那么第一轮发给 DeepSeek 的核心内容是：

```json
[
  {
    "role": "system",
    "content": "You are a concise AI Agent learning assistant.\nAnswer clearly, ask for clarification when needed, and avoid inventing facts."
  },
  {
    "role": "user",
    "content": "什么是 AI Agent？"
  }
]
```

假设 DeepSeek 第一轮回复：

```text
AI Agent 是一种能够理解目标、规划步骤，并在需要时调用工具来完成任务的 AI 系统。
```

用户第二轮继续问：

```text
它和普通聊天机器人有什么区别？
```

那么第二轮发给 DeepSeek 的核心内容会变成：

```json
[
  {
    "role": "system",
    "content": "You are a concise AI Agent learning assistant.\nAnswer clearly, ask for clarification when needed, and avoid inventing facts."
  },
  {
    "role": "user",
    "content": "什么是 AI Agent？"
  },
  {
    "role": "assistant",
    "content": "AI Agent 是一种能够理解目标、规划步骤，并在需要时调用工具来完成任务的 AI 系统。"
  },
  {
    "role": "user",
    "content": "它和普通聊天机器人有什么区别？"
  }
]
```

如果 DeepSeek 第二轮回复：

```text
普通聊天机器人主要负责回答当前问题；AI Agent 除了回答，还会围绕目标进行规划、调用工具、观察结果，并根据结果继续执行。
```

用户第三轮继续问：

```text
那它为什么需要工具？
```

那么第三轮发给 DeepSeek 的核心内容会继续变长：

```json
[
  {
    "role": "system",
    "content": "You are a concise AI Agent learning assistant.\nAnswer clearly, ask for clarification when needed, and avoid inventing facts."
  },
  {
    "role": "user",
    "content": "什么是 AI Agent？"
  },
  {
    "role": "assistant",
    "content": "AI Agent 是一种能够理解目标、规划步骤，并在需要时调用工具来完成任务的 AI 系统。"
  },
  {
    "role": "user",
    "content": "它和普通聊天机器人有什么区别？"
  },
  {
    "role": "assistant",
    "content": "普通聊天机器人主要负责回答当前问题；AI Agent 除了回答，还会围绕目标进行规划、调用工具、观察结果，并根据结果继续执行。"
  },
  {
    "role": "user",
    "content": "那它为什么需要工具？"
  }
]
```

关键点是：模型本身不会自动记住上一轮内容。程序必须把前面相关的 `user` 和 `assistant` 消息再次放进 `messages`，模型才能基于上下文回答后续问题。

这也带来一个工程问题：对话越长，`messages` 越长，请求成本和延迟都会增加。当前 Demo 01 为了简单，会把本次进程里的完整历史都带上；后续 Demo 会逐步学习如何限制历史长度、做摘要记忆，或者用 RAG 检索相关上下文。

这和 Chat Completions API 的 messages 格式一致。`to_dict()` 方法负责把 Python 对象转换成请求 API 时需要的字典结构。

### 3. DeepSeek 客户端

DeepSeek 请求封装在 `DeepSeekClient`：

```python
client = DeepSeekClient(
    api_key=config.api_key,
    base_url=config.base_url,
    model=config.model,
)
```

调用时只需要传入消息列表：

```python
answer = client.chat(messages)
```

内部会构造 OpenAI-compatible 请求：

```text
POST https://api.deepseek.com/chat/completions
Authorization: Bearer <DEEPSEEK_API_KEY>
Content-Type: application/json
```

请求体核心字段：

```json
{
  "model": "deepseek-v4-flash",
  "messages": [],
  "temperature": 0.7,
  "max_tokens": 1024,
  "stream": false
}
```

这些字段的含义：

`model` 表示使用哪个 DeepSeek 模型。本 Demo 默认使用 `deepseek-v4-flash`，因为它适合入门阶段的普通聊天和低成本试验。你可以在 `.env` 里通过 `DEEPSEEK_MODEL` 修改。

`messages` 是完整对话上下文。它是一个数组，里面每条消息都有 `role` 和 `content`。模型不是只看当前这一句话，而是看这组 messages 后再生成回复。

`temperature` 控制回答的随机性。值越低，回答越稳定、越保守；值越高，回答越发散、越有创造性。本 Demo 用 `0.7`，属于比较均衡的设置。做事实问答、代码生成、结构化输出时可以调低，例如 `0.1` 到 `0.3`；做头脑风暴、文案创作时可以适当调高。

`max_tokens` 控制这次回复最多生成多少 token。这里的 `1024` 不是字数，而是模型使用的 token 数量上限。中文、英文、标点和代码都会被切成 token。这个值太小，回复可能被截断；太大，会增加成本和等待时间。

`stream` 控制是否流式返回。`false` 表示等模型完整生成后一次性返回，代码更简单，适合第一个 Demo。`true` 表示模型边生成边返回，用户能像 ChatGPT 一样逐字看到输出，但代码需要处理流式响应。后续如果做前端聊天界面，可以再开启 streaming。

### 4. 错误处理

`src/agent/llm.py` 里定义了统一异常：

```python
class DeepSeekAPIError(RuntimeError):
    pass
```

当前会处理几类错误：

- DeepSeek 返回 HTTP 错误。
- 网络请求失败。
- API 返回的不是合法 JSON。
- JSON 结构里没有 assistant content。

在 `src/main.py` 中，如果某次请求失败，会打印错误并移除刚加入的用户消息，避免失败请求污染后续对话历史。

### 5. 命令行对话循环

入口在 `src/main.py`。

启动后先放入一条 system message：

```python
messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)]
```

每轮对话流程：

```text
读取用户输入
-> 如果是 /exit 或 /quit，退出
-> 追加 user message
-> 调用 DeepSeek
-> 追加 assistant message
-> 打印回复
```

当前对话历史只保存在内存里，程序退出后不会保存。持久化记忆会在后续 Demo 里实现。

### 6. 为什么先不用框架

这个 Demo 没有使用 LangChain、LangGraph、OpenAI SDK 或 DeepSeek SDK。原因是第一步需要先看清楚 Agent 最底层的请求链路：

```text
配置 -> prompt -> messages -> HTTP request -> response parsing -> CLI loop
```

等后面加入工具调用、RAG、工作流时，再逐步引入更适合的抽象。

## Setup

```bash
make setup
```

然后编辑 `.env`，填入你的 DeepSeek API Key：

```text
DEEPSEEK_API_KEY=your-real-api-key
```

## Run

```bash
make run
```

聊天过程中可以用下面两个命令退出：

```text
/exit
/quit
```

## Test

```bash
make test
```

当前测试覆盖：

- `.env` 配置读取。
- 系统环境变量覆盖 `.env`。
- 缺少 API Key 时给出明确错误。
- DeepSeek 请求 payload 是否符合预期。
- API 响应缺少 assistant content 时是否报错。

## Notes

DeepSeek 提供 OpenAI-compatible 的 Chat Completions API。这个 Demo 有意只使用 Python 标准库，所以暂时没有依赖安装步骤。

`.env.example` 里的默认模型是 `deepseek-v4-flash`。如果需要，可以把 `DEEPSEEK_MODEL` 改成其他 DeepSeek chat 模型。

## Next Step

Demo 02 会在这个基础上继续演进：让模型输出稳定 JSON，并用 schema 校验模型输出。
