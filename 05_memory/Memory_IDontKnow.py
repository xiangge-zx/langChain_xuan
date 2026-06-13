
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain.chat_models import init_chat_model

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings as cfg

llm = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    temperature=cfg.DEEPSEEK_TEMPERATURE,
    base_url=cfg.DEEPSEEK_BASE_URL,
)

prompt = PromptTemplate.from_template(
    "请根据用户问题作答：{question}"
)
parser = StrOutputParser()

chain = prompt | llm | parser

print(chain.invoke({"question": "你好，我是大煊，你怎么称呼？"}))
print(chain.invoke({"question": "你还记得我刚才自我介绍的名字吗？"}))

"""
你好，大煊！我是 DeepSeek，由深度求索研发的大语言模型。很高兴认识你！
抱歉，我无法得知你刚才提到的名字。每次调用我都是独立处理当前问题，不会保留上一轮对话的信息。

解释：
我们刚刚在本地程序里，前一轮告诉 DeepSeek 的信息，下一轮就被“遗忘了”。
但如果在 DeepSeek 网页版里聊天，它能记住多轮对话——那是网页端实现了历史记忆功能。
"""
