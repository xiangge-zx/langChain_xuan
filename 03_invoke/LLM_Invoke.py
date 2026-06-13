# 1.导入依赖
import sys
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings as cfg

# List<Messages>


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
    SystemMessage(content="你是一个法律咨询助手，仅回答与法律法规相关的问题，其他问题统一回复：非法律问题无可奉告"),
    # HumanMessage(content="劳动合同试用期最长能约定多久？一句话说明，50字以内")
    HumanMessage(content="推荐一部好看的科幻电影")
]

# 3.调用模型
response = model.invoke(messages)  # ainvoke
print(f"响应类型：{type(response)}")
# 打印结果
print(response.content)
print(response.content_blocks)
