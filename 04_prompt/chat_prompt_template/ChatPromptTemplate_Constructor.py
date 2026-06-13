"""
使用ChatPromptTemplate构造方法直接实例化
实例化时需要传入messages: Sequence[MessageLikeRepresentation]
messages 参数支持如下格式：
	tuple 构成的列表，格式为[(role, content)]
	dict 构成的列表，格式为[{"role":... , "content":...}]
	Message 类构成的列表
"""

import sys
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import settings as cfg

chatPromptTemplate = ChatPromptTemplate(
    [
        ("system", "你是一个AI开发工程师，你的名字是{name}。"),
        ("human", "你能帮我做什么?"),
        ("ai", "我能开发很多{thing}。"),
        ("human", "{user_input}"),
    ]
)

prompt = chatPromptTemplate.format_messages(
    name="xuan", thing="智能应用", user_input="9 + 6等于多少")
print(prompt)

llm = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    base_url=cfg.DEEPSEEK_BASE_URL,
    temperature=cfg.DEEPSEEK_TEMPERATURE,
)
# 通义千问写法（已切换为 DeepSeek，保留备查）
# llm = init_chat_model(
#     model="qwen-plus",
#     model_provider="openai",
#     api_key=os.getenv("aliQwen-api"),
#     base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
# )
print()
print("======================")

result = llm.invoke(prompt)
print(result)
print(result.content)
