
from langchain.chat_models import init_chat_model
from langchain_core.chat_history import InMemoryChatMessageHistory
from loguru import logger

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings as cfg

llm = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    base_url=cfg.DEEPSEEK_BASE_URL,
)

history = InMemoryChatMessageHistory()

history.add_user_message("我是大煊，平时最爱琢磨怎么把 LangChain 玩明白")

ai_message = llm.invoke(history.messages)

logger.info(f"第一次回答\n{ai_message.content}")

history.add_message(ai_message)

history.add_user_message("我叫啥？刚才说我平时爱干什么？")

ai_message2 = llm.invoke(history.messages)

logger.info(f"第二次回答\n{ai_message2.content}")

history.add_message(ai_message2)

for message in history.messages:
    logger.info(message.content)
