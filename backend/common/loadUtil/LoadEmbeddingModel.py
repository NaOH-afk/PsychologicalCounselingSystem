"""
    加载词向量模型
"""

import os

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

# 懒加载：第一次请求则加载，之后同进程直接复用
_embedding=None


def load_embedding_model():
    global _embedding  # 声明为全局变量

    # 首次加载
    if _embedding is None:
        print("首次加载词向量模型 -【Embedding Model】···")

        _embedding=HuggingFaceEmbeddings(
            model_name=os.getenv('EMBEDDING_MODEL_PATH'),
            model_kwargs = {
                "device": "cpu",
                "local_files_only": True,
            }
        )

    return _embedding
