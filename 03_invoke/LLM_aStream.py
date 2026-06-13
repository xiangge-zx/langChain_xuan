# 1.导入依赖（新增 asyncio 用于运行异步程序）
import asyncio
import sys
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings as cfg

# 2.实例化模型（DeepSeek，配置见项目根目录 settings.py）
model = init_chat_model(
    model=cfg.DEEPSEEK_MODEL,
    model_provider="openai",
    api_key=cfg.require_api_key(),
    base_url=cfg.DEEPSEEK_BASE_URL,
    temperature=cfg.DEEPSEEK_TEMPERATURE,
)

# 构建消息列表
messages = [
    SystemMessage(content="你叫链仔，是一名耐心的AI编程向导"),
    HumanMessage(content="说说你的身份和主要能力")
]


# 3.异步流式调用大模型（定义异步函数）
async def async_stream_call():
    # astream 返回异步生成器，无需 await 修饰，直接赋值
    response = model.astream(messages)
    print(f"响应类型：{type(response)}") # 响应类型：<class 'async_generator'>

    # 异步遍历异步生成器（必须使用 async for，不可用普通 for）
    # 异步遍历异步生成器（必须使用 async for，不可用普通 for）
    # 异步遍历异步生成器（必须使用 async for，不可用普通 for）
    async for chunk in response:
        # 刷新缓冲区，实现流式打印（无换行、即时输出）
        print(chunk.content, end="", flush=True)
    print("\n")

# 4.运行异步函数
if __name__ == "__main__":
    asyncio.run(async_stream_call())
