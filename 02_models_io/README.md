# 第 2 章：Model I/O — Predict 层

本章聚焦 Model I/O 流水线中的 **Predict（调模型）**：怎么调 ChatModel、标准参数怎么传、返回的 `AIMessage` 怎么读。Prompt 模板、Output Parser、多厂商全面对比不在本章范围。

## 本章目标

### 能干嘛？

**Model I/O** 把「跟大模型打交道」拆成 **Format → Predict → Parse**（拼输入 → 调模型 → 解析输出）。本章蹲在中间的 **Predict** 层。

### 有啥用？

- 知道 `invoke` 只是 Model I/O 的一环，后续学 Prompt、Parser 不迷路
- 分清 LLM / ChatModel / Embeddings 各自入口
- 返回的是 `AIMessage` 对象，能拆 `content`、`response_metadata`、`usage_metadata`
- 掌握 `temperature`、`max_tokens`、`bind` 等标准参数
- DeepSeek 走 OpenAI 兼容接口，配置好 `.env` 即可连

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| `.env` | 项目根目录 [`.env`](../.env)，由 [`settings.py`](../settings.py) 加载 |
| 配置模块 | [`settings.py`](../settings.py) |
| 核心键名 | `DEEPSEEK_*`（默认）、`QWEN_*`（多厂商示例可选） |

## Model I/O 三件套

```mermaid
graph TD
    subgraph ModelIO [Model I/O]
        direction TB
        subgraph Format
            A1[输入变量]
            A2[Prompt 模板]
            A3[拼接后的提示词]
            A1 --> A3
            A2 --> A3
        end
        subgraph Predict
            B1[LLM / ChatModel]
            B2[模型输出]
            A3 --> B1 --> B2
        end
        subgraph Parse
            C1[Output Parser]
            C2[结构化输出]
            B2 --> C1 --> C2
        end
    end
```

典型的 `invoke("你是谁")` 跳过了 Format 和 Parse；本章把 Predict 讲清楚。

## 模型三分法

| 模型类型 | 输入 | 输出 | 典型场景 |
|----------|------|------|----------|
| **LLM** | 纯文本字符串 | 文本字符串 | 摘要、改写、单轮问答 |
| **ChatModel** | 消息列表 | **AIMessage** | 助手、客服、Agent |
| **Embeddings** | 文本或列表 | 浮点向量 | RAG 检索（本章只认脸） |

实操主走 **ChatModel**。`invoke("你是谁")` 是语法糖，底层会包成 `HumanMessage`。

## 脚本索引

### 主调试入口：`ModelIO_MiniMax.py`

| CLI 参数 | 演示点 | 运行命令 |
|----------|--------|----------|
| `--v03` | 0.3 `ChatOpenAI` + `invoke` | `python 02_models_io/ModelIO_MiniMax.py --v03` |
| `--v10` | 1.0 `init_chat_model` + `invoke` | `python 02_models_io/ModelIO_MiniMax.py --v10` |
| `--messages` | 消息列表 `SystemMessage` + `HumanMessage` | `python 02_models_io/ModelIO_MiniMax.py --messages` |
| `--params` | `temperature` 对比（默认 0/0.7/1，各连调 3 次） | `python 02_models_io/ModelIO_MiniMax.py --params` |
| `--params --temps 0,0.7,1` | 自定义温度列表 | 同上 |
| `--limits` | `max_tokens`、`stop` 演示 | `python 02_models_io/ModelIO_MiniMax.py --limits` |
| `--all` | 运行全部场景 | `python 02_models_io/ModelIO_MiniMax.py --all` |

### 其他示例脚本

| 文件 | 演示点 |
|------|--------|
| [`ModelIO_Init_chat_model.py`](ModelIO_Init_chat_model.py) | `init_chat_model` 基础用法 |
| [`ModelIO_Params.py`](ModelIO_Params.py) | 标准参数演示 |
| [`ModelIO_DeepSeek.py`](ModelIO_DeepSeek.py) | DeepSeek 集成示例 |
| [`ModelIO_Qwen.py`](ModelIO_Qwen.py) | 通义千问集成示例 |

## 核心知识点

### 消息列表

ChatModel 核心是**多轮对话**。需要设定系统角色、保留历史、Agent 工具调用时，必须用消息列表：

```python
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.chat_models import init_chat_model
import settings as cfg

model = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    base_url=cfg.DEEPSEEK_BASE_URL,
)
messages = [
    SystemMessage(content="你是一个肌肉男，只回答健身相关问题"),
    HumanMessage(content="你是谁？"),
]
response = model.invoke(messages)
print(response.content)
```

### 标准参数

| 参数 | 含义 |
|------|------|
| `temperature` | 温度，越高越随机；越低越确定 |
| `max_tokens` | 生成内容的最大 token 数 |
| `stop` | 遇到停止词立刻停止生成 |
| `timeout` | 请求超时 |
| `max_retries` | 最大重试次数 |

传参两条路（Javaer 类比）：

- **构造器**：创建时的默认配置，像 `application.yml`
- **`bind()`**：单次临时覆盖，像请求级参数覆盖

```python
# 构造器默认
model = init_chat_model(..., temperature=0.7, max_tokens=100)

# 单次 bind 覆盖
response = model.bind(temperature=0, max_tokens=30).invoke("写一句关于春天的词")
```

### 返回值：`AIMessage` 不是 `str`

`model.invoke(...)` 返回 **`AIMessage`**，业务通常读 `.content`；排错、看 token 需认整条对象。

| 字段 | 作用 |
|------|------|
| `content` | 模型生成的正文（最常用） |
| `response_metadata` | 厂商原始元数据（`token_usage`、`model_name` 等） |
| `usage_metadata` | LangChain 统一 token 统计（有则优先） |
| `tool_calls` | 模型决定调工具时出现 |
| `invalid_tool_calls` | 解析失败的 tool call |

读取顺序：`.content` → `.usage_metadata` → `.response_metadata` → `.tool_calls`。

## 官方文档

| 资源 | 链接 |
|------|------|
| Models（Model I/O 总览） | https://docs.langchain.com/oss/python/langchain/models |
| Chat 模型集成列表 | https://docs.langchain.com/oss/python/integrations/chat |
| 模型参数 | https://docs.langchain.com/oss/python/langchain/models#parameters |
| 1.0 迁移指南 | https://docs.langchain.com/oss/python/migrate/langchain-v1 |
