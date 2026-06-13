# pip install langchain-community
# pip install dashscope

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import HumanMessage

import settings

chatLLM = ChatTongyi(
    model=settings.QWEN_MODEL,
    api_key=settings.require_qwen_api_key(),
    streaming=True,
    model_provider="openai",
)

print(chatLLM.invoke("你是谁"))

print("*" * 60)

res = chatLLM.stream([HumanMessage(content="你好，你是谁")], streaming=True)
for r in res:
    print("chat resp:", r.content)
