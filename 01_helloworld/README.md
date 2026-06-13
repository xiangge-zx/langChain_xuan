# 第 1 章：LangChain Hello World

本章只做到最小可运行：初始化模型、`invoke` 调通、认识返回值；并对比 **0.3 风格 API** 与 **1.0 `init_chat_model`** 的差异。Agent、RAG 等后续章节再展开。

## 本章目标

### 能干嘛？

LangChain 是开源的 Agent 工程框架，帮开发者统一各家 LLM 的调用方式。本章在 **Models** 组件最底层完成一次模型调用。

### 有啥用？

- 不用手写 HTTP 调 OpenAI 兼容接口
- 切换模型或厂商时，主要改配置参数
- 为后续 Prompt、Chain、Memory 学习打基础
- 理解 0.3 / 1.0 两种写法，便于阅读老项目与新项目

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| 虚拟环境 | 项目根目录 `python -m venv .venv` 后激活 |
| 依赖 | 项目根目录 [`requirements.txt`](../requirements.txt) |
| 配置 | 项目根目录 [`.env`](../.env) + [`settings.py`](../settings.py) |

`.env` 至少配置：

```ini
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=1.0
```

根目录 [`settings.py`](../settings.py) 统一加载 `.env`；各脚本 `import settings`。

## 脚本索引

| 文件 | 演示点 | 运行命令（项目根目录） |
|------|--------|------------------------|
| [`GetEnvInfo.py`](GetEnvInfo.py) | 打印已安装包版本 | `python 01_helloworld/GetEnvInfo.py` |
| [`LangChainV0.3.py`](LangChainV0.3.py) | 0.3 风格 `ChatOpenAI` | `python 01_helloworld/LangChainV0.3.py` |
| [`LangChainV1.0.py`](LangChainV1.0.py) | 1.0 `init_chat_model` | `python 01_helloworld/LangChainV1.0.py` |
| [`LangChain_MoreV1.0.py`](LangChain_MoreV1.0.py) | 1.0 扩展对照 | `python 01_helloworld/LangChain_MoreV1.0.py` |

## 0.3 vs 1.0 对比

LangChain 演进类似 Spring：底层细节逐步外包，调用入口越来越统一。

| Spring 演进 | 你在干啥 | LangChain 对应 |
|-------------|----------|----------------|
| Spring 3/4 手写 Bean | 厂商、参数写死在初始化里 | **0.3 风格** `ChatOpenAI(...)` |
| Spring Boot 自动配置 | 统一入口，你只关心业务 | **1.0** `init_chat_model(...)` |

| 维度 | 0.3 风格 | 1.0 |
|------|----------|-----|
| 模型初始化 | `ChatOpenAI(model=..., api_key=..., base_url=...)` | `init_chat_model(model=..., model_provider="openai", ...)` |
| 集成包 | `langchain-openai` | `langchain` + partner 包 |
| 调用 | `llm.invoke("你是谁").content` | `model.invoke("你是谁").content` |

### 最小代码对照

**0.3 — `LangChainV0.3.py`：**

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

**1.0 — `LangChainV1.0.py`：**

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

## 官方文档

| 资源 | 链接 |
|------|------|
| LangChain 主站 | https://docs.langchain.com/ |
| Component architecture | https://docs.langchain.com/oss/python/langchain/component-architecture |
| 1.0 迁移指南 | https://docs.langchain.com/oss/python/migrate/langchain-v1 |
| DeepSeek OpenAI 兼容 | https://api-docs.deepseek.com/ |
