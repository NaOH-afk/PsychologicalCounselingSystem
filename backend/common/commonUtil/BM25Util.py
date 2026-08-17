"""
    BM25工具：分词器、创建BM25对象、计算得分排名

    中文名字：稀疏检索：实现过程，底层原理，怎么算

    向量检索：稠密检索，实现
"""

import jieba
from langchain_core.documents import Document
from rank_bm25 import BM25Okapi


# 中文停用词表（常见停用词，避免无意义词干扰BM25排序）
STOP_WORDS = set([
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都",
    "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会",
    "着", "没有", "看", "好", "自己", "这", "那", "他", "她", "它", "们",
    "这个", "那个", "什么", "哪", "怎么", "吗", "呢", "吧", "啊", "哦",
    "还", "被", "把", "让", "从", "对", "与", "但", "而", "或", "所",
    "为", "以", "及", "可", "可以", "能", "能够", "应该", "需要", "已经",
    "虽然", "如果", "因为", "所以", "只是", "还是", "不过", "然后",
    "之", "其", "中", "等", "等等", "即", "使", "向", "将", "按", "当",
    "于", "由", "比", "除了", "关于", "以及", "并且", "此外", "另外",
    "过", "着", "来", "去", "做", "作", "像", "如", "如同", "由于",
])


# 分词器函数
def tokenizer(text):
    res=jieba.cut(text)  # 把一段中文分成一个个词：房东不退押金怎么办-->房东、不、退、押金、怎么办
    res_list=[item for item in res \
              if item.strip() not in STOP_WORDS and len(item.strip())>=1]
    return res_list


# 创建BM25对象函数
def create_bm25(vector_db):
    origin_docs=vector_db.get()
    # 向量库中存储的样子：{ids:[id列表]，documents:[纯文本列表]，metadatas:[纯元数据列表]，...}

    # 取出纯文本等，后续构造Document对象：重排序的context需要这样的格式
    ids=origin_docs['ids']
    documents=origin_docs['documents']
    metadatas=origin_docs['metadatas']

    # 构造Document对象：[Document(id, page_content, metadata={}), ...]
    docs_document_list=[
        Document(
            id=ids[i],
            page_content=documents[i],
            metadata={'source': metadatas[i]}
        )
        for i in range(len(ids))
    ]

    # 分词
    token_list=[tokenizer(text) for text in documents]

    # 创建BM25对象：：使用向量库中的纯文本分词创建的
    bm25=BM25Okapi(token_list)

    # 返回BM25对象和Document对象列表【后者用于重排序的context和检索后找文档】
    return bm25, docs_document_list


# BM25检索函数
def bm25_search(bm25, docs_document_list, question, k=5):
    # 问题分词
    question_token=tokenizer(question)

    # 根据问题分词将进行【相似度检索】：获得得分【排名】
    rank_res=bm25.get_scores(question_token)

    # 链接索引，便于找文档
    rank_list=[{index: round(sc, 4)} for index, sc in enumerate(rank_res)]

    # 根据得分排名，找对应的文档
    rank_list.sort(key=lambda x: list(x.values())[0], reverse=True)

    # 取出对应的文档：也是Document对象，【后续用于重排序的context】
    bm25_result=[]
    for item in rank_list[:k]:
        for i in item.keys():
            bm25_result.append(docs_document_list[i])

    return bm25_result


# 懒加载：第一次请求则加载，之后同进程直接复用
_bm25_cache=None


# 获取BM25对象函数
def get_bm25(vector_db):
    global _bm25_cache

    if _bm25_cache is None:
        print("首次加载BM25对象 -【BM25】···")

        _bm25_cache=create_bm25(vector_db)

    return _bm25_cache


# 知识库更新后手动刷新函数
def refresh_bm25(vector_db):
    global _bm25_cache

    print("刷新BM25对象 -【BM25】···")

    # 重新创建对象
    _bm25_cache=create_bm25(vector_db)

    return _bm25_cache