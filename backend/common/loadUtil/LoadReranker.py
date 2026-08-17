
import os

from dotenv import load_dotenv
from FlagEmbedding import FlagReranker

load_dotenv()

# 懒加载：第一次请求则加载，之后同进程直接复用
_reranker=None


def load_reranker():
    global _reranker  # 声明为全局变量

    # 首次加载
    if _reranker is None:
        print("首次加载重排序模型 -【Reranker】···")

        _reranker=FlagReranker(
            model_name_or_path=os.getenv('RERANKER_MODEL_NAME_OR_PATH'),
            use_fp16=True
        )

    return _reranker
