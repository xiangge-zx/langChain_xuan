"""
可持续记忆（RunnableWithMessageHistory）
"""

from langchain.chat_models import init_chat_model
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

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

store = {}


def get_session_history(session_id: str):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]


prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个耐心的中文助理，会结合上文连贯作答。"),
    MessagesPlaceholder("history"),
    ("human", "{question}")
])

memory_chain = prompt | llm | StrOutputParser()

with_history = RunnableWithMessageHistory(
    memory_chain,
    get_session_history,
    input_messages_key="question",
    history_messages_key="history",
)

cfg_run = {"configurable": {"session_id": "user-001"}}

print("用户：我是大煊，Javaer 一枚。")
print("AI：", with_history.invoke({"question": "我是大煊，Javaer 一枚。"}, cfg_run))

print("\n 用户：你记得我叫啥不？")
print("AI：", with_history.invoke({"question": "你记得我叫啥不？"}, cfg_run))
