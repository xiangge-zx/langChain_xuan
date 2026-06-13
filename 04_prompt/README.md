# 第 4 章：提示词模板（Prompt Template）

本章聚焦 Model I/O 的 **Format（拼输入）**：`PromptTemplate`（文本模板）与 `ChatPromptTemplate`（对话模板），含 `MessagesPlaceholder` 与 JSON/YAML 外部加载。`FewShotPromptTemplate`、`PipelinePrompt`、Output Parser 本章只认脸。

## 本章目标

### 能干嘛？

把提示词写成带 `{占位符}` 的字符串或消息列表，调用时填入变量，生成最终发给模型的输入。类似 MyBatis 的 `#{}` 占位符——业务逻辑与提示词文案解耦。

### 有啥用？

- 角色切换只改变量，不用复制整段提示词
- 用户问题、时间、检索片段等动态塞进模板
- `ChatPromptTemplate` 按 `system` / `human` / `ai` 拆分多轮消息
- `MessagesPlaceholder` 为历史聊天记录留插槽
- Prompt 存 JSON/YAML，改文案不用改 Python 代码
- Agent 主链路几乎都用 `ChatPromptTemplate`；`PromptTemplate` 适合无状态内部子任务

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| `.env` | 项目根目录 [`.env`](../.env)，由 [`settings.py`](../settings.py) 加载 |
| 核心依赖 | `langchain==1.0.0`、`langchain-openai==1.0.0`（见根目录 [`requirements.txt`](../requirements.txt)）；调模型示例用 DeepSeek |

## Format 在 Model I/O 中的位置

```mermaid
graph TD
    subgraph ModelIO [Model I/O]
        subgraph Format
            A1[用户输入 / 变量]
            A2[PromptTemplate / ChatPromptTemplate]
            A3[拼好的字符串或消息列表]
            A1 --> A2 --> A3
        end
        subgraph Predict
            B1[ChatModel]
            B2[invoke 等]
            A3 --> B1 --> B2
        end
    end
```

## 模板家族

| 类型 | 适用场景 | 本章 |
|------|----------|------|
| `PromptTemplate` | 文本生成，字符串拼接变量 | **重点** |
| `ChatPromptTemplate` | ChatModel，多角色多轮消息 | **重点** |
| `FewShotPromptTemplate` | 少样本示例 | 了解 |
| `PipelinePrompt` | 多个子 Prompt 管道组合 | 了解 |

## 脚本索引

### `prompt_templates/` — 文本模板

| 文件 | 演示点 | 运行命令 |
|------|--------|----------|
| [`PromptTemplate_Constructor.py`](prompt_templates/PromptTemplate_Constructor.py) | 构造器创建 | `python 04_prompt/prompt_templates/PromptTemplate_Constructor.py` |
| [`PromptTemplate_FromTemplate.py`](prompt_templates/PromptTemplate_FromTemplate.py) | `from_template`（推荐） | `python 04_prompt/prompt_templates/PromptTemplate_FromTemplate.py` |
| [`PromptTemplate_PartialVariables.py`](prompt_templates/PromptTemplate_PartialVariables.py) | `partial_variables` 预设变量 | `python 04_prompt/prompt_templates/PromptTemplate_PartialVariables.py` |
| [`PromptTemplate_Combined.py`](prompt_templates/PromptTemplate_Combined.py) | `+` 组合子模板 | `python 04_prompt/prompt_templates/PromptTemplate_Combined.py` |
| [`method/PromptTemplate_FormatMethod.py`](prompt_templates/method/PromptTemplate_FormatMethod.py) | `format()` 返回 `str` | `python 04_prompt/prompt_templates/method/PromptTemplate_FormatMethod.py` |
| [`method/PromptTemplate_InvokeMethod.py`](prompt_templates/method/PromptTemplate_InvokeMethod.py) | `invoke()` 返回 `PromptValue` | `python 04_prompt/prompt_templates/method/PromptTemplate_InvokeMethod.py` |
| [`method/PromptTemplate_PartialMethod.py`](prompt_templates/method/PromptTemplate_PartialMethod.py) | `partial()` 链式绑定 | `python 04_prompt/prompt_templates/method/PromptTemplate_PartialMethod.py` |

### `chat_prompt_template/` — 对话模板

| 文件 | 演示点 | 运行命令 |
|------|--------|----------|
| [`ChatPromptTemplate_Constructor.py`](chat_prompt_template/ChatPromptTemplate_Constructor.py) | 构造器 | `python 04_prompt/chat_prompt_template/ChatPromptTemplate_Constructor.py` |
| [`ChatPromptTemplate_FormatMessages.py`](chat_prompt_template/ChatPromptTemplate_FormatMessages.py) | `format_messages` / `invoke` / `format` | `python 04_prompt/chat_prompt_template/ChatPromptTemplate_FormatMessages.py` |
| [`parameter/ChatPromptTemplate_TupleParam.py`](chat_prompt_template/parameter/ChatPromptTemplate_TupleParam.py) | tuple 入参 `("human", "...")` | `python 04_prompt/chat_prompt_template/parameter/ChatPromptTemplate_TupleParam.py` |
| [`parameter/ChatPromptTemplate_DictParam.py`](chat_prompt_template/parameter/ChatPromptTemplate_DictParam.py) | dict 入参 | `python 04_prompt/chat_prompt_template/parameter/ChatPromptTemplate_DictParam.py` |
| [`parameter/ChatPromptTemplate_MessageParam.py`](chat_prompt_template/parameter/ChatPromptTemplate_MessageParam.py) | Message 类入参 | `python 04_prompt/chat_prompt_template/parameter/ChatPromptTemplate_MessageParam.py` |
| [`placeholder/ChatPromptTemplate_ExplicitPlaceholder.py`](chat_prompt_template/placeholder/ChatPromptTemplate_ExplicitPlaceholder.py) | 显式 `MessagesPlaceholder` | `python 04_prompt/chat_prompt_template/placeholder/ChatPromptTemplate_ExplicitPlaceholder.py` |
| [`placeholder/ChatPromptTemplate_ImplicitPlaceholder.py`](chat_prompt_template/placeholder/ChatPromptTemplate_ImplicitPlaceholder.py) | 隐式 `("placeholder", "{memory}")` | `python 04_prompt/chat_prompt_template/placeholder/ChatPromptTemplate_ImplicitPlaceholder.py` |

### `load_external/` — 外部文件加载

| 文件 | 演示点 | 运行命令 |
|------|--------|----------|
| [`PromptLoadDemo01.py`](load_external/PromptLoadDemo01.py) | 从 `prompt.json` 加载 | `cd 04_prompt/load_external` 后 `python PromptLoadDemo01.py` |
| [`PromptLoadDemo02.py`](load_external/PromptLoadDemo02.py) | 从 `prompt.yaml` 加载 | `cd 04_prompt/load_external` 后 `python PromptLoadDemo02.py` |

> `load_prompt` 路径相对**进程当前工作目录**，运行外部加载示例前需 `cd` 到 `load_external` 目录。

### 其他

| 文件 | 演示点 |
|------|--------|
| [`ImportPromptEnv.py`](ImportPromptEnv.py) | 四种消息角色列表示意 |

## 核心知识点

### `PromptTemplate` 三种填法

| 方法 | 返回 | 何时用 |
|------|------|--------|
| `format()` | `str` | 脚本调试 |
| `invoke()` | `PromptValue` | LCEL 链路；`.to_string()` / `.to_messages()` |
| `partial()` | 新 `PromptTemplate` | 分阶段填变量 |

**注意入参形态不同：**

```python
# format：关键字参数
template.format(role="Java后端", question="归并排序怎么写？")

# invoke：字典
template.invoke({"role": "Java后端", "question": "归并排序怎么写？"})
```

### `ChatPromptTemplate` 三种入参

LangChain 1.0 推荐 **tuple** 写法 `("system", "...")`，比 Legacy 的 `[HumanMessage, ...]` 更简洁：

```python
from langchain_core.prompts import ChatPromptTemplate

chat_prompt = ChatPromptTemplate([
    ("system", "你是AI助手，你的名字叫{name}。"),
    ("human", "请问：{question}"),
])
messages = chat_prompt.format_messages(name="xuan", question="RAG是什么")
```

| 方法 | 返回 |
|------|------|
| `format_messages()` | `List[BaseMessage]`，最常用 |
| `invoke()` | `PromptValue` |
| `format()` | 整段压成一个大字符串 |

### `MessagesPlaceholder`

历史消息条数不固定时，在模板里留插槽，调用时塞 `List[Message]`：

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个资深的Python应用开发工程师"),
    MessagesPlaceholder("memory"),
    ("human", "{question}"),
])
```

隐式简写：`("placeholder", "{memory}")` 等价于 `MessagesPlaceholder("memory")`。

### 外部加载

```python
from langchain_core.prompts import load_prompt

template = load_prompt("prompt.json", encoding="utf-8")
print(template.format(name="xuan", what="励志的"))
```

`prompt.json` / `prompt.yaml` 中 `_type`、`input_variables` 必须与 `template` 里的 `{变量}` 对齐。

### Agent Prompt 骨架（认脸）

| 消息块 | 作用 |
|--------|------|
| `system` | 人设、边界、工具说明 |
| `MessagesPlaceholder("chat_history")` | 历史对话 |
| `human` | 用户本轮输入 |
| `MessagesPlaceholder("agent_scratchpad")` | ReAct 思考 + 工具往返 |

## 官方文档

| 资源 | 链接 |
|------|------|
| Prompts API | https://reference.langchain.com/python/langchain_core/prompts/ |
| Prompt engineering concepts | https://docs.langchain.com/langsmith/prompt-engineering-concepts |
| Component architecture | https://docs.langchain.com/oss/python/langchain/component-architecture |
| LangChain Models | https://docs.langchain.com/oss/python/langchain/models |
