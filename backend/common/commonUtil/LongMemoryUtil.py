"""
    总结长期记忆工具
"""

import os
import json

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from chat.util.Prompt import LONG_MEMORY_PROMPT

load_dotenv()


# 总结长期记忆函数
def get_long_memory_summary(old_summery_and_new_content: str):
    llm=ChatOllama(
        model=os.getenv('OLLAMA_MODEL_NAME'),
        base_url=os.getenv('OLLAMA_BASE_URL')
    )

    # 组装messages：提示词+【旧摘要+新对话】
    messages=[
        {'role': 'system', 'content': LONG_MEMORY_PROMPT},
        {'role': 'user', 'content': old_summery_and_new_content.strip()}
    ]

    # 解析失败容错处理
    try:
        long_memory_summary=llm.invoke(messages)
        long_memory_summary=json.loads(long_memory_summary.content)

        long_memory_summary_result=long_memory_summary['summary']

        return long_memory_summary_result

    except Exception as e:
        print(e)
        return ''
