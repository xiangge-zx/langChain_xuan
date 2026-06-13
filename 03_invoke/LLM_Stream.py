# 1.导入依赖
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

# 3.流式调用大模型
response = model.stream(messages)
print(f"响应类型：{type(response)}")
# 流式打印结果
for chunk in response:
    # 刷新缓冲区 (无换行符，缓冲区未刷新，内容可能不会立即显示)
    print(chunk.content, end="",flush=True)
print("\n")

