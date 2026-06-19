# 第 6 章：工具调用（Tools）

本章从 `@tool` 定义到 `bind_tools` + LCEL 手动链，跑通 OpenWeather 天气查询 Demo。ReAct / `create_react_agent` 等多轮自动选工具不在本章范围。

## 本章目标

### 能干嘛？

**Tool Calling**（工具调用）让 ChatModel 根据工具描述，决定**调哪个外部函数、传什么参数**。LLM 本身不执行函数——它只输出调用意图；真正发 HTTP、读数据库的是 Python 代码。

### 有啥用？

- 用户问「上海现在几度」，模型能根据 `get_weather` 的 docstring 选对工具并传 `loc`，而不是瞎编气温
- `@tool` + docstring 相当于给模型看的接口文档——缺了它模型大概率乱调
- `bind_tools` 把工具清单注册进模型上下文
- `JsonOutputKeyToolsParser` 从模型回复里提取函数名和入参
- 工具返回 OpenWeather 原始 JSON 时，再接 `PromptTemplate | llm | StrOutputParser` 才能输出口语化中文

## 环境与依赖

| 项 | 说明 |
|----|------|
| Python | 3.10+ |
| `.env` | 项目根目录 [`.env`](../.env)，由 [`settings.py`](../settings.py) 加载 |
| 配置模块 | [`settings.py`](../settings.py) |
| 模型 | DeepSeek OpenAI 兼容接口（全仓库第 1–6 章统一） |
| 额外依赖 | `httpx`、`loguru`、`pydantic`（见根目录 [`requirements.txt`](../requirements.txt)） |

`.env` 至少配置：

```ini
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
OPENWEATHER_API_KEY=你的密钥
```

OpenWeather 密钥可在 [OpenWeather API Keys](https://home.openweathermap.org/api_keys) 免费申请。

> `.env` 已在 `.gitignore` 中，请勿提交真实密钥。

## Tool 调用流程

```mermaid
flowchart LR
    Q[用户提问] --> M["llm.bind_tools"]
    M --> P[JsonOutputKeyToolsParser]
    P --> T[get_weather]
    T --> R["PromptTemplate + llm"]
    R --> A[口语化回答]
```

实现工具调用三件事：

1. **定义**：`@tool` + docstring / `args_schema`
2. **绑定**：`llm.bind_tools([...])` 把工具清单交给模型
3. **执行与翻译**：`| parser | tool | output_prompt | llm` 跑函数并把结果翻成人话

## 脚本索引

| 文件 | 演示点 | 运行命令 |
|------|--------|----------|
| [`settings.py`](../settings.py) | 统一加载 DeepSeek / OpenWeather 配置 | — |
| [`Tool_AddNumberTool.py`](Tool_AddNumberTool.py) | `@tool` 基础用法与元信息 | `python 06_tools/Tool_AddNumberTool.py` |
| [`Tool_AddNumberToolPro.py`](Tool_AddNumberToolPro.py) | `args_schema` + Pydantic 参数校验 | `python 06_tools/Tool_AddNumberToolPro.py` |
| [`PydanticDemo.py`](PydanticDemo.py) | `StrictInt` vs 宽松 `int` 对照 | `python 06_tools/PydanticDemo.py` |
| [`QueryWeatherTool.py`](QueryWeatherTool.py) | OpenWeather HTTP 工具单独调用 | `python 06_tools/QueryWeatherTool.py` |
| [`LLMQueryWeatherDemo.py`](LLMQueryWeatherDemo.py) | `bind_tools` + LCEL 完整天气链 | `python 06_tools/LLMQueryWeatherDemo.py` |

建议跑通顺序：`Tool_AddNumberTool.py` → `Tool_AddNumberToolPro.py` → `PydanticDemo.py` → `QueryWeatherTool.py` → `LLMQueryWeatherDemo.py`。

## 核心知识点

### `@tool` 装饰器

`@tool` 把普通 Python 函数注册成 LangChain 工具。函数名即工具 ID，类型注解生成参数 schema，**docstring 是模型决定是否调用的主要依据**。

```python
from langchain.tools import tool

@tool
def add_number(a: int, b: int) -> int:
    """两个整数相加"""
    return a + b

result = add_number.invoke({"a": 1, "b": 12})
print(add_number.name, add_number.description, add_number.args)
```

### 参数 schema 选型

| 场景 | 做法 |
|------|------|
| 简单函数暴露给模型 | `@tool` + docstring |
| 参数要字段说明/校验 | `@tool(args_schema=YourModel)` |
| 模型选工具并传参 | `llm.bind_tools` + `JsonOutputKeyToolsParser` |
| 工具返回原始数据要人话 | 再接 `PromptTemplate \| llm \| StrOutputParser` |

参数复杂时，用 Pydantic `BaseModel` 定义 `args_schema`，`Field(description=...)` 会写进模型读到的 schema。`PydanticDemo.py` 对比 `StrictInt`（拒绝类型转换）与宽松 `int`（`"123"` 可转 `123`）。

### `bind_tools` + LCEL 手动链

`bind_tools` 只让模型**知道**有哪些工具，**不会**自动发 HTTP。必须把 `| parser | get_weather` 接进 LCEL 管道；工具返回 JSON 后，二次 Prompt 把结果翻成用户能读的句子——整条链类似 Controller 调 Service 拿 DTO，再转 VO 给前端。

```python
import settings
from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import JsonOutputKeyToolsParser, StrOutputParser
from langchain_core.prompts import PromptTemplate
from QueryWeatherTool import get_weather

llm = init_chat_model(
    model=settings.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
)

llm_with_tools = llm.bind_tools([get_weather])
parser = JsonOutputKeyToolsParser(key_name=get_weather.name, first_tool_only=True)
get_weather_chain = llm_with_tools | parser | get_weather

output_prompt = PromptTemplate.from_template(
    "根据下方 OpenWeather JSON，用口语化中文描述当前天气：\n{weather_json}"
)
output_chain = output_prompt | llm | StrOutputParser()
full_chain = get_weather_chain | (lambda x: {"weather_json": x}) | output_chain
```

### 常见注意点

- **docstring 必填**：打印 `tool.name`、`tool.description`、`tool.args`，确认模型「读到的接口文档」不为空
- **中国城市用英文 loc**：OpenWeather 的 `q` 参数需 `Shenzhen`、`shanghai` 等英文拼写，中文城市名可能返回空
- **`key_name` 对齐工具名**：`JsonOutputKeyToolsParser(key_name=get_weather.name)` 必须与 `@tool` 函数名一致
- **密钥走 settings**：`OPENWEATHER_API_KEY`、`DEEPSEEK_API_KEY` 放根目录 `.env`，代码里 `settings.require_*_api_key()`，勿硬编码

## 官方文档

| 资源 | 链接 |
|------|------|
| Tools | https://docs.langchain.com/oss/python/langchain/tools |
| Built-in tools 集成列表 | https://docs.langchain.com/oss/python/integrations/tools |
| Component architecture | https://docs.langchain.com/oss/python/langchain/component-architecture |
| LangChain 主站 | https://docs.langchain.com/ |
