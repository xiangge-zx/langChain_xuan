# LangChain 0.3 风格 API 对比（ChatOpenAI + DeepSeek）
# 在 .venv（LangChain 1.0.0，见 requirements.txt）中运行

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_openai import ChatOpenAI

import settings

# MiniMax 写法（已切换，保留备查）
# llm = ChatOpenAI(
#     model="MiniMax-M2.7",
#     api_key=settings.require_api_key(),
#     base_url="https://api.minimaxi.com/v1",
#     temperature=1.0,
# )

llm = ChatOpenAI(
    model=settings.DEEPSEEK_MODEL,
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
    temperature=settings.DEEPSEEK_TEMPERATURE,
)

response = llm.invoke("你是谁")

print(response)
print()
print(response.content)
