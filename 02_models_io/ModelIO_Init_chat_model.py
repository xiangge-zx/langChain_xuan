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
)

print(model.invoke("你是谁").content)
