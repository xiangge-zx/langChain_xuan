import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_deepseek import ChatDeepSeek

import settings

model = ChatDeepSeek(
    model=settings.DEEPSEEK_MODEL,
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=settings.require_api_key(),
)

print(model.invoke("什么是LangChain?100字以内回答，简洁"))
