import sys
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import JsonOutputKeyToolsParser, StrOutputParser
from langchain_core.prompts import PromptTemplate
from loguru import logger

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings
from QueryWeatherTool import get_weather

llm = init_chat_model(
    model=settings.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
)

# 将模型与工具绑定，使其能够调用 get_weather 工具
llm_with_tools = llm.bind_tools([get_weather])

# 创建解析器，用于提取工具调用结果中的 JSON 数据
parser = JsonOutputKeyToolsParser(key_name=get_weather.name, first_tool_only=True)

# 构建工具调用链：模型 -> 解析器 -> 调用天气工具
get_weather_chain = llm_with_tools | parser | get_weather
# get_weather_chain = llm_with_tools

# 将 OpenWeather 原始 JSON 转成用户可读的中文描述
output_prompt = PromptTemplate.from_template(
    """你是天气播报助手。根据下方 OpenWeather JSON，用 2～4 句口语化中文描述当前天气。

必须包含：城市、天气现象、气温（及体感若有）、湿度、风力方向与等级。
可附一句穿衣或出行建议。禁止输出 JSON、列表或 Markdown。

天气数据：
{weather_json}

风格参考：「深圳现在多云，气温 -1℃，体感略闷热约 10℃，湿度 75%，东南风 2 级。短袖即可，适合户外。」"""
)

output_parser = StrOutputParser()

# 构建最终输出链：提示模板 -> 模型 -> 输出解析器
output_chain = output_prompt | llm | output_parser

# 完整链路：天气查询链 -> 包装为 dict -> 自然语言输出链
full_chain = get_weather_chain | (lambda x: {"weather_json": x}) | output_chain
# full_chain = get_weather_chain

result = full_chain.invoke("请问深圳今天的天气如何？")
logger.info(result)
