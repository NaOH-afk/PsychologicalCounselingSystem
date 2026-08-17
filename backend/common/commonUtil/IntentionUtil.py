import json
import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama

from chat.util.Prompt import INTENTION_PROMPT


load_dotenv()

def recognize_user_intention(question: str):
    llm=ChatOllama(
        model=os.getenv('OLLAMA_MODEL_NAME'),
        base_url=os.getenv('OLLAMA_BASE_URL')
    )

    # 构造messages列表：提示词+用户问题
    messages=[
        {'role': 'system', 'content': INTENTION_PROMPT},
        {'role': 'user', 'content': question.strip()},
    ]

    # 调用llm判断意图
    intention_res=llm.invoke(messages)
    # Langchain调用AI返回的样子/intention_res的样子：AIMessage(content='{'is_psychology': , 'confidence': ''}', ...)
    # content中是字符串
    # 先取content属性，再转换成字典格式，再在content中取键值对

    intention_res=json.loads(intention_res.content)
    is_psychology=intention_res['is_psychology']

    # 返回is_psychology的true or false
    return is_psychology
