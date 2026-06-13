# 第 5 章：对话记忆（Memory）

本章解决多轮对话「失忆」问题：从对照实验到 `RunnableWithMessageHistory`，内存版跑通，再可选落 Redis。老版 `ConversationChain` 只认脸；LangGraph Checkpointer 不在本章范围。

## 本章目标

### 能干嘛？

**Memory** 管理**短期对话上下文**：把用户和模型之前说过的话存起来，下次请求拼进 Prompt，让模型能「前言搭后语」。模型本身不会自动记住上一轮——是**应用层**在读历史、写历史。

### 有啥用？

- 用户第二轮问「刚才那个订单号是多少」，不用重复粘贴上下文
- 按 `session_id` 隔离不同用户，对话不串线
- `InMemoryChatMessageHistory` 进程重启即丢；`RedisChatMessageHistory` 可落盘
- `RunnableWithMessageHistory` 与 LCEL `prompt | llm | parser` 无缝套壳
- 存储后端可换：内存、文件、Redis、ES——换 `get_session_history` 即可

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| `.env` | 项目根目录 [`.env`](../.env)，由 [`settings.py`](../settings.py) 加载 |
| 配置模块 | [`settings.py`](../settings.py) |
| 模型 | DeepSeek OpenAI 兼容接口（全仓库第 1–5 章统一） |
| 额外依赖 | `redis==5.3.1`、`loguru`（见根目录 [`requirements.txt`](../requirements.txt)） |

`.env` 至少配置：

```ini
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
REDIS_URL=redis://localhost:26379
```

## Memory 工作流程

```mermaid
flowchart LR
    Q[用户输入] --> P["Prompt: history + question"]
    MEM[(Memory)] --> P
    P --> M[Model]
    M --> A[回答]
    Q --> MEM
    A --> MEM
```

实现记忆三件事：

1. **读**：从记忆组件取出历史对话
2. **拼**：历史 + 当前输入塞进 Prompt
3. **写**：本轮问答写回记忆组件

## 脚本索引

| 文件 | 演示点 | 运行命令 |
|------|--------|----------|
| [`settings.py`](../settings.py) | 统一加载 DeepSeek / Redis 配置 | — |
| [`Memory_IDontKnow.py`](Memory_IDontKnow.py) | **对照实验**：无 Memory 时第二轮「我不知道」 | `python 05_memory/Memory_IDontKnow.py` |
| [`Memory_InMemoryChatMessageHistory.py`](Memory_InMemoryChatMessageHistory.py) | 手动维护 `InMemoryChatMessageHistory` | `python 05_memory/Memory_InMemoryChatMessageHistory.py` |
| [`Memory_RunnableWithMessageHistory.py`](Memory_RunnableWithMessageHistory.py) | `RunnableWithMessageHistory` + 单 session 内存版 | `python 05_memory/Memory_RunnableWithMessageHistory.py` |
| [`Memory_RunnableWithMessageHistoryV2.py`](Memory_RunnableWithMessageHistoryV2.py) | 多 `session_id` 隔离的内存版 | `python 05_memory/Memory_RunnableWithMessageHistoryV2.py` |
| [`Memory_RedisChatMessageHistory.py`](Memory_RedisChatMessageHistory.py) | Redis 持久化 + 交互式对话（**可选**） | `python 05_memory/Memory_RedisChatMessageHistory.py` |
| [`RedisEnvCheck.py`](RedisEnvCheck.py) | Redis 连接检查 | `python 05_memory/RedisEnvCheck.py` |

## 核心知识点

### 对照实验：为什么「失忆」

[`Memory_IDontKnow.py`](Memory_IDontKnow.py) 两轮 `invoke` 彼此独立——上一轮内容根本没传进去。网页版能记住，是因为前端/服务端每次请求前把历史拼好了。

### 手动拼历史 vs `RunnableWithMessageHistory`

早期 `ConversationChain` 把提示模板和内存绑死，与 LCEL 不太合拍。LangChain 0.3.x 起推荐 **`RunnableWithMessageHistory`**：链仍是 `prompt | llm | parser`，外面套壳，通过 `get_session_history` 决定历史存哪儿。

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory

store = {}

def get_session_history(session_id: str):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个耐心的中文助理。"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

chain = prompt | llm | StrOutputParser()

with_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="question",
    history_messages_key="history",
)

cfg = {"configurable": {"session_id": "user-001"}}
with_history.invoke({"question": "我是大煊。"}, cfg)
with_history.invoke({"question": "你记得我叫啥不？"}, cfg)
```

### 存储后端选型

| 实现 | 特性 |
|------|------|
| `InMemoryChatMessageHistory` | 内存，进程退出即丢 |
| `FileChatMessageHistory` | 文件，单机持久化 |
| `RedisChatMessageHistory` | Redis，多实例共享、可持久化 |
| `ElasticsearchChatMessageHistory` | ES，适合检索型场景 |

### Redis 可选节

- 默认 `REDIS_URL=redis://localhost:26379`（redisStack 常用端口）
- `session_id` 像「登录账号」——不同 ID 各自一份历史
- 脚本末尾 `redis_client.save()` 是开发时强制刷盘；生产一般交给 Redis 持久化策略
- 没 Redis 也能跟完前面内存版

## 官方文档

| 资源 | 链接 |
|------|------|
| Short-term memory | https://docs.langchain.com/oss/python/langchain/short-term-memory |
| Component architecture | https://docs.langchain.com/oss/python/langchain/component-architecture |
| Chat message histories | https://python.langchain.com/docs/integrations/memory/ |
| LangChain 主站 | https://docs.langchain.com/ |
