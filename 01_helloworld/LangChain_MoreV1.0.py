# LangChain 1.0+：init_chat_model 另一种写法（与 LangChainV1.0.py 等价，便于对照）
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

print(model.invoke("你是谁").content)
