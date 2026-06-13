# LangChain 1.0+ 使用方式（init_chat_model + DeepSeek）
# 需在 .venv（requirements.txt）中运行

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain.chat_models import init_chat_model

import settings

model = init_chat_model(
    model=settings.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=settings.require_api_key(),
    base_url=settings.DEEPSEEK_BASE_URL,
    temperature=settings.DEEPSEEK_TEMPERATURE,
)

# MiniMax 写法（已切换，保留备查）
# model = init_chat_model(
#     model="MiniMax-M2.7",
#     model_provider="openai",
#     api_key=settings.require_api_key(),
#     base_url="https://api.minimaxi.com/v1",
#     temperature=1.0,
# )

print(model.invoke("你是谁").content)
