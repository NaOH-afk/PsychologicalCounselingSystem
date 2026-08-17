import json
import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama

from chat.util.Prompt import NEW_CHAT_TOPIC_PROMPT

load_dotenv()


# 总结对话主题函数
def get_chat_topic(question: str):
    llm=ChatOllama(
        model=os.getenv('OLLAMA_MODEL_NAME'),
        base_url=os.getenv('OLLAMA_BASE_URL')
    )

    # 组装messages：提示词+用户问题
    messages=[
        {'role': 'system', 'content': NEW_CHAT_TOPIC_PROMPT},
        {'role': 'user', 'content': question.strip()},
    ]

    # 解析失败容错处理
    try:
        topic_res=llm.invoke(messages)
        topic_res=json.loads(topic_res.content)

        topic=topic_res['topic']

        return topic

    except Exception as e:
        print(e)
        return ''
