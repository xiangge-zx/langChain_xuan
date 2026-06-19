# LangChain 学习脚手架

面向 Java 背景开发者的 LangChain **1.0** 分章示例仓库：从 Hello World 到 Model I/O、六种模型调用、提示词模板、多轮对话记忆、工具调用。每章配有可运行脚本与独立 README，按目录循序渐进即可复习。

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-1.0.0-green)

## 学习路线

| 章 | 目录 | 主题 | Model I/O 环节 |
|----|------|------|----------------|
| 1 | [01_helloworld](01_helloworld/) | Hello World、0.3 vs 1.0 写法 | Predict（入门） |
| 2 | [02_models_io](02_models_io/) | ChatModel、`AIMessage`、标准参数 | Predict |
| 3 | [03_invoke](03_invoke/) | `invoke` / `stream` / `batch` 等六种入口 | Predict |
| 4 | [04_prompt](04_prompt/) | `PromptTemplate`、`ChatPromptTemplate` | Format |
| 5 | [05_memory](05_memory/) | 多轮记忆、`RunnableWithMessageHistory` | Format + Chains |
| 6 | [06_tools](06_tools/) | `@tool`、`bind_tools`、OpenWeather 手动链 | Chains + Agents 认脸 |

```mermaid
flowchart LR
    ch1[01_HelloWorld] --> ch2[02_ModelIO]
    ch2 --> ch3[03_Invoke]
    ch3 --> ch4[04_Prompt]
    ch4 --> ch5[05_Memory]
    ch5 --> ch6[06_Tools]
```

## LangChain 版本选择：0.3 风格 vs 1.0

企业项目里常见两种写法并存：**0.3 风格**直接实例化厂商集成类（如 `ChatOpenAI`）；**1.0** 用统一工厂 `init_chat_model`。演进路径类似 Spring：从手写 `DataSource` / `JdbcTemplate`，到 Boot 自动配置统一入口。

| 维度 | 0.3 风格 | 1.0 |
|------|----------|-----|
| 导入 | `from langchain_openai import ChatOpenAI` | `from langchain.chat_models import init_chat_model` |
| 初始化 | `ChatOpenAI(model=..., api_key=..., base_url=...)` | `init_chat_model(model=..., model_provider="openai", ...)` |
| 调用 | `llm.invoke("你是谁").content` | `model.invoke("你是谁").content` |
| Python | 历史项目常见 3.9+ | **3.10+**（本仓库要求） |
| 集成包 | `langchain-openai` 等 partner 包 | `langchain` + partner 包 |

**选型建议**：新项目优先 **1.0** + `init_chat_model`；维护老代码或对照学习时可保留 0.3 风格示例（见第 1 章 `LangChainV0.3.py`）。

### 代码对照（最小调用）

**0.3 风格：**

```python
from langchain_openai import ChatOpenAI
import settings

llm = ChatOpenAI(
    model=settings.DEEPSEEK_MODEL,
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
    temperature=settings.DEEPSEEK_TEMPERATURE,
)
print(llm.invoke("你是谁").content)
```

**1.0：**

```python
from langchain.chat_models import init_chat_model
import settings

model = init_chat_model(
    model=settings.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
    temperature=settings.DEEPSEEK_TEMPERATURE,
)
print(model.invoke("你是谁").content)
```

## 项目配置约定

本仓库按常见 Python 学习/脚手架项目惯例，**配置集中在仓库根目录**：

| 文件 | 作用 |
|------|------|
| [`settings.py`](settings.py) | **统一配置**：加载根目录 `.env`，导出各模型密钥与 `require_api_key()` |
| [`.env`](.env) | 真实密钥（已在 `.gitignore`，不入库；键名见 `settings.py` 文件头注释） |
| [`requirements.txt`](requirements.txt) | Python 依赖与版本锁定 |

各章脚本统一 `import settings`（子目录运行时先将项目根目录加入 `sys.path`，见 `settings.ensure_root_on_path()`）。

## 快速开始

### 1. 环境

- Python **3.10+**
- 建议在项目根目录创建虚拟环境

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -r requirements.txt
```

### 2. 配置密钥

在项目根目录新建 `.env` 并填入密钥（键名见 [`settings.py`](settings.py) 文件头注释）：

```ini
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=1.0
```

**所有章共用** 项目根目录 [`.env`](.env)（`settings.py` 自动加载；若根目录无 `.env`，会回退读取 `01_helloworld/.env`）：

| 变量 | 用途 | 涉及章节 |
|------|------|----------|
| `DEEPSEEK_API_KEY` | DeepSeek API Key | 第 1–6 章 |
| `DEEPSEEK_BASE_URL` | DeepSeek 接口地址 | 第 1–6 章 |
| `DEEPSEEK_MODEL` | 模型名，默认 `deepseek-chat` | 第 1–6 章 |
| `DEEPSEEK_TEMPERATURE` | 温度，默认 `1.0`（第 5 章 Memory 示例可用 `0.0`） | 第 1–6 章 |
| `REDIS_URL` | Redis 连接（可选） | 第 5 章 Redis 示例 |
| `QWEN_API_KEY` | 通义千问密钥（可选） | 第 2 章多厂商示例 |
| `OPENWEATHER_API_KEY` | OpenWeather 天气 API Key | 第 6 章天气 Tool |

> `.env` 已在 `.gitignore` 中，请勿提交真实密钥。

### 3. 验证安装

```powershell
python 01_helloworld\GetEnvInfo.py
python 01_helloworld\LangChainV1.0.py
```

## LangChain 六大组件（入门地图）

| 组件 | 作用 | 本仓库涉及章 |
|------|------|--------------|
| **Models** | 与 LLM / Chat 模型对话 | 第 1–3 章 |
| **Prompts** | 模板化提示词 | 第 4 章 |
| **Chains** | 多步流水线 | 第 5–6 章（`prompt \| llm \| parser`、Tool 链） |
| **Memory** | 多轮对话上下文 | 第 5 章 |
| **Agents** | 模型决定调哪个 Tool | 第 6 章（手动 Tool 链） |
| **Indexes** | 文档加载、向量检索（RAG） | 后续扩展 |

官方 [Component architecture](https://docs.langchain.com/oss/python/langchain/component-architecture) 与经典「六大组件」并非一一对应，但作为学习地图足够用。

## 章节目录

- [第 1 章：Hello World](01_helloworld/README.md)
- [第 2 章：Model I/O](02_models_io/README.md)
- [第 3 章：六种模型调用](03_invoke/README.md)
- [第 4 章：提示词模板](04_prompt/README.md)
- [第 5 章：对话记忆](05_memory/README.md)
- [第 6 章：工具调用](06_tools/README.md)

## 依赖（固定版本）

| 包 | 版本 |
|----|------|
| langchain | 1.0.0 |
| langchain-openai | 1.0.0 |
| langchain-community | 0.4.0 |
| python-dotenv | 1.0.1 |
| openai | 1.109.1 |
| redis | 5.3.1 |
| loguru | >= 0.7.0 |
| httpx | 0.28.1 |

## 官方文档

| 资源 | 链接 |
|------|------|
| LangChain 主站 | https://docs.langchain.com/ |
| Python 组件架构 | https://docs.langchain.com/oss/python/langchain/component-architecture |
| 1.0 迁移指南 | https://docs.langchain.com/oss/python/migrate/langchain-v1 |
| Models（Model I/O） | https://docs.langchain.com/oss/python/langchain/models |
| Prompts API | https://reference.langchain.com/python/langchain_core/prompts/ |
| Short-term memory | https://docs.langchain.com/oss/python/langchain/short-term-memory |
