
import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from common.loadUtil.LoadEmbeddingModel import load_embedding_model

load_dotenv()

# 懒加载：第一次请求则加载，之后同进程直接复用
# 相较于生命周期函数初始化为变量，懒加载代码修改量更少
_chroma_conn=None

def get_chroma_conn():
    global _chroma_conn  # 声明为全局变量

    # 首次加载
    if _chroma_conn is None:
        print("首次加载向量库连接 -【Chroma_DB】···")

        _chroma_conn=Chroma(
        collection_name=os.getenv('COLLECTION_NAME'),
        persist_directory=os.getenv('CHROMA_PATH'),
        embedding_function=load_embedding_model()
    )

    return _chroma_conn
