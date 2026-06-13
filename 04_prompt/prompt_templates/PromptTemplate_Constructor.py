import os

from langchain.chat_models import init_chat_model
# 方式1：使用构造方法实例化提示词模板
from langchain_core.prompts import PromptTemplate

# 创建一个PromptTemplate对象，用于生成格式化的提示词模板
# 该模板包含两个变量：role（角色）和question（问题）
template = PromptTemplate(
    template="你是一个专业的{role}工程师，请回答我的问题给出回答，我的问题是：{question}",
    input_variables=['role', 'question']
)

# 使用模板格式化具体的提示词内容
# 将role替换为"Java后端"，question替换为"归并排序怎么写？"
prompt = template.format(role="Java后端",question="归并排序怎么写,只要代码其它不要，简洁")

# 输出格式化后的提示词内容
print(prompt)# 你是一个专业的Java后端工程师，请回答我的问题给出回答，我的问题是：归并排序怎么写,只要代码其它不要，简洁
print(type(prompt))


# model = init_chat_model(
#     model="qwen-plus",
#     model_provider="openai",
#     api_key=os.getenv("aliQwen-api"),
#     base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
# )
# result = model.invoke(prompt)
# print(result.content)
# print("\n\n")
#
#
#
# # 使用构造方法实例化提示词模板
# template = PromptTemplate(
#     template="请评价{product}的优缺点，包括{aspect1}和{aspect2}。",
#     input_variables=["product", "aspect1", "aspect2"],
# )
#
# # 使用模板生成提示词带有关键字参数的用法
# prompt_1 = template.format(product="机械键盘", aspect1="手感", aspect2="轴体")
# prompt_2 = template.format(product="游戏手柄", aspect1="延迟", aspect2="兼容性")
#
# print(prompt_1)  # 请评价机械键盘的优缺点，包括手感和轴体。
# print(prompt_2)  # 请评价游戏手柄的优缺点，包括延迟和兼容性。
