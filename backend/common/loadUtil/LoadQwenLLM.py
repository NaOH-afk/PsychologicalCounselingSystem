
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

# 懒加载：第一次请求则加载，之后同进程直接复用
_llm=None

def load_qwen_llm():
    global _llm  # 声明为全局变量

    # 首次加载
    if _llm is None:
        print("首次加载千问大模型 -【Qwen LLM】···")

        _llm=ChatOpenAI(
            api_key=os.getenv('DASHSCOPE_API_KEY'),
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            model=os.getenv("LLM_MODEL_NAME"),
            streaming=True,
        )

    return _llm
