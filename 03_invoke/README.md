# 第 3 章：六种模型调用方式

本章在 **Predict** 层把 ChatModel 的六个 Runnable 入口跑通：`invoke`、`stream`、`batch` 及异步版 `ainvoke`、`astream`、`abatch`。讲清各自适用场景与选型思路。

## 本章目标

### 能干嘛？

ChatModel 按「同步/异步」「单次/批量」「是否流式」三个维度，统一暴露六个调用入口。换 MiniMax、OpenAI 还是其他 Chat 模型，调用姿势一致。

### 有啥用？

- `invoke`：脚本调试、单步 Agent 决策最顺手
- `stream`：聊天 UI 打字机效果
- `batch`：评测集、批量摘要，比手写 for 循环省事
- `ainvoke` / `astream` / `abatch`：FastAPI、WebSocket 等高并发异步场景
- 理解四种消息角色，为 Prompt 模板和 Agent 打基础

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| 配置 | 项目根目录 [`.env`](../.env) + [`settings.py`](../settings.py) |
| 写法 | 统一 `init_chat_model`（1.0）+ DeepSeek OpenAI 兼容接口 |

## 六种调用选型

| 方法 | 同步/异步 | 输入特点 | 典型场景 | 脚本 |
|------|-----------|----------|----------|------|
| `invoke` | 同步 | 单条，等完整结果 | 脚本调试、简单问答 | [`LLM_Invoke.py`](LLM_Invoke.py) |
| `ainvoke` | 异步 | 单条 | FastAPI、并发 IO | [`LLM_aInvoke.py`](LLM_aInvoke.py) |
| `stream` | 同步流 | 单条，逐 chunk 返回 | 聊天 UI 打字机 | [`LLM_Stream.py`](LLM_Stream.py) |
| `astream` | 异步流 | 单条 | 异步 WebSocket 推送 | [`LLM_aStream.py`](LLM_aStream.py) |
| `batch` | 同步批 | 多条并行 | 离线批处理、评测集 | [`LLM_Batch.py`](LLM_Batch.py) |
| `abatch` | 异步批 | 多条 | 高并发批任务 | [`LLM_aBatch.py`](LLM_aBatch.py) |

```mermaid
flowchart TD
    q[要调几次模型]
    q --> one[一次]
    q --> many[多次]
    one --> sync1{要边生成边显示吗}
    sync1 -->|否_同步| inv[invoke]
    sync1 -->|是_同步| st[stream]
    one --> async1{在async里吗}
    async1 -->|是_不要流式| ainv[ainvoke]
    async1 -->|是_要流式| ast[astream]
    many --> sync2{同步够用吗}
    sync2 -->|是| bat[batch]
    sync2 -->|否| abat[abatch]
```

### Agent 场景粗分

| 方法组 | Agent 里干啥 |
|--------|--------------|
| `invoke` / `ainvoke` | 单步决策、工具结果汇编 |
| `stream` / `astream` | 最终答案流式推给用户 |
| `batch` / `abatch` | 可并行的独立子任务 |

## 四种消息角色

| 角色 | LangChain 类 | 作用 |
|------|--------------|------|
| **system** | `SystemMessage` | 全局约束：人设、边界 |
| **user** / **human** | `HumanMessage` | 用户本轮问题 |
| **assistant** / **ai** | `AIMessage` | 历史回复，多轮上下文 |
| **tool** | `ToolMessage` | 工具执行结果（Agent 场景） |

[`ImportPromptEnv.py`](ImportPromptEnv.py) 演示了四种角色的消息列表示意。

## 脚本索引

在项目根目录、已激活虚拟环境时运行：

| 命令 | 演示点 |
|------|--------|
| `python 03_invoke/LLM_Invoke.py` | 同步单次 + `SystemMessage` 约束 |
| `python 03_invoke/LLM_Stream.py` | 同步流式打字机 |
| `python 03_invoke/LLM_Batch.py` | 同步批量 |
| `python 03_invoke/LLM_aInvoke.py` | 异步单次 |
| `python 03_invoke/LLM_aStream.py` | 异步流式 |
| `python 03_invoke/LLM_aBatch.py` | 异步批量 |

### 最小代码片段

**`invoke` + 消息列表：**

```python
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage
import settings as cfg

model = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    base_url=cfg.DEEPSEEK_BASE_URL,
)
messages = [
    SystemMessage(content="你是一个法律咨询助手，仅回答法律问题"),
    HumanMessage(content="劳动合同试用期最长多久？"),
]
print(model.invoke(messages).content)
```

**`stream` 流式：**

```python
for chunk in model.stream(messages):
    print(chunk.content, end="", flush=True)
print()
```

**`batch` 批量：**

```python
questions = ["问题1", "问题2", "问题3"]
responses = model.batch(questions)
```

**异步 `ainvoke`：**

```python
import asyncio

async def main():
    response = await model.ainvoke("用一句话说明 RAG 是什么")
    print(response.content)

asyncio.run(main())
```

## 官方文档

| 资源 | 链接 |
|------|------|
| Models（六种入口） | https://docs.langchain.com/oss/python/langchain/models |
| Chat 模型集成 | https://docs.langchain.com/oss/python/integrations/chat |
| Component architecture | https://docs.langchain.com/oss/python/langchain/component-architecture |
