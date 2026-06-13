from langchain_core.prompts import ChatPromptTemplate


chatPromptTemplate = ChatPromptTemplate(
    [
        ("system", "你是一个AI开发工程师，你的名字是{name}。"),
        ("human", "你能帮我做什么?"),
        ("ai", "我能开发很多{thing}。"),
        ("human", "{user_input}"),
    ]
)

prompt = chatPromptTemplate.format_messages(name="xuan", thing="智能应用", user_input="9 + 6等于多少")
print(prompt)