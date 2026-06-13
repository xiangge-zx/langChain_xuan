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

questions = [
    "什么是缓存穿透？简洁回答，字数控制在100以内",
    "Java里volatile关键字解决什么问题？简洁回答，字数控制在100以内",
    "Spring Boot和Spring Cloud分别负责什么？简洁回答，字数控制在100以内"
]


# 3.异步批量调用大模型（定义异步函数封装异步操作）
# abatch() 是异步方法，需要基于 async/await 语法构建异步程序，并用 asyncio 驱动运行
async def async_batch_call():
    # 调用 model.abatch() 异步批量处理请求，需用 await 修饰（关键）
    response = await model.abatch(questions)
    print(f"响应类型：{type(response)}")

    # 遍历结果并格式化输出（与原来的同步版本格式一致）
    for q, r in zip(questions, response):
        print(f"问题：{q}\n回答：{r.content}\n")


# 4.运行异步函数
if __name__ == "__main__":
    asyncio.run(async_batch_call())