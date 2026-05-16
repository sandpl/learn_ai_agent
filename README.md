# AI Agent Learning Demos

这个仓库用于逐步学习 AI Agent 开发。所有 Demo 放在同一个 Git 仓库下，每个 Demo 一个独立目录，后一个 Demo 会基于前一个 Demo 的代码继续迭代。

课程规划见：[AI_AGENT_COURSE.md](AI_AGENT_COURSE.md)

## 当前进度

已完成：

```text
demo_01_chat_agent/
```

Demo 01 是一个最小命令行聊天 Agent：读取用户输入，调用 DeepSeek Chat Completions API，然后输出回复。

## 项目结构

```text
.
├── README.md
├── AI_AGENT_COURSE.md
├── .gitignore
├── Makefile
└── demo_01_chat_agent/
    ├── Makefile
    ├── README.md
    ├── pyproject.toml
    ├── .env.example
    ├── src/
    │   ├── main.py
    │   └── agent/
    │       ├── config.py
    │       ├── llm.py
    │       └── prompts.py
    └── tests/
        ├── test_config.py
        └── test_llm.py
```

## 环境要求

当前 Demo 只需要 Python 标准库：

```bash
python3 --version
```

建议使用 Python 3.9 或以上版本。

Demo 01 暂时不需要安装第三方依赖。

## Make 命令

在仓库根目录可以使用统一入口：

```bash
make help
make list
make setup-demo-01
make demo-01
make demo-01-test
make test
```

常用命令：

```bash
make demo-01
```

等价于进入 `demo_01_chat_agent` 后执行 `make run`。

## 启动 Demo 01

进入 Demo 目录：

```bash
cd demo_01_chat_agent
```

如果是首次运行，复制环境变量模板：

```bash
cp .env.example .env
```

然后编辑 `.env`，填入你的 DeepSeek API Key：

```text
DEEPSEEK_API_KEY=your-real-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash
```

启动聊天 Agent：

```bash
make run
```

也可以在仓库根目录直接运行：

```bash
make demo-01
```

启动成功后会看到：

```text
Demo 01 Chat Agent. Type /exit or /quit to leave.
you>
```

输入问题即可开始对话。退出命令：

```text
/exit
/quit
```

## 运行测试

在 `demo_01_chat_agent` 目录下运行：

```bash
make test
```

当前应该看到 5 个测试通过。

在仓库根目录也可以运行全部当前 Demo 的测试：

```bash
make test
```

## 配置说明

Demo 01 支持两种配置来源：

- `demo_01_chat_agent/.env`
- 系统环境变量

系统环境变量优先级更高。

需要的配置：

```text
DEEPSEEK_API_KEY   必填，DeepSeek API Key
DEEPSEEK_BASE_URL  可选，默认 https://api.deepseek.com
DEEPSEEK_MODEL     可选，默认 deepseek-v4-flash
```

真实 `.env` 已经被根目录 `.gitignore` 忽略，不应该提交到 Git。

## 后续 Demo 约定

后续每个 Demo 都会放在独立目录中：

```text
demo_02_structured_agent/
demo_03_tool_agent/
demo_04_file_agent/
...
```

开发方式：

1. 复制上一个 Demo 的核心代码。
2. 在新 Demo 目录中增加一层 Agent 能力。
3. 保留可运行入口和测试。
4. 不回头破坏旧 Demo，确保每一步都可以独立运行和复习。
