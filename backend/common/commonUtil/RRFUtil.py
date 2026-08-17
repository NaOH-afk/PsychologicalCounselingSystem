


def rrf(vector_result, bm25_result):
    score_dict={}
    docs_dict={}

    # 先把向量检索结果存到字典中
    # vector_result的样子：Document对象列表：[Document(id, page_content, metadata={}), ...]
    for index, item in enumerate(vector_result, start=1):
        score_dict[item.id]=round(1/(index+60), 4)
        docs_dict[item.id]=item  # 装的就是Document对象，后面重排序的context要用

    # 把BM25存到字典，键相同的融合；不同直接保留为单独的元素
    # BM25样子是手动包装成：Document对象列表：[Document(id, page_content, metadata={}), ...]
    for index, item in enumerate(bm25_result, start=1):
        score_dict[item.id]=score_dict.get(item.id, 0)+round(1/(index+60), 4)
        docs_dict[item.id]=item

    # 对排名字典转列表排序，稍后通过id获取源文档
    # 现在排名字典的样子：{k:v, k:v, ...}
    # 转列表为：[{k:v}, {k:v}, ...]
    score_list=[{k:v} for k, v in score_dict.items()]
    # 排序
    score_list.sort(key=lambda x: list(x.values())[0], reverse=True)

    # 取源文档，最终docs_res的样子是：Document对象列表：[Document(id, page_content, metadata={}), ...]
    docs_res=[]
    for item in score_list:
        for i in item.keys():
            docs_res.append(docs_dict[i])

    return docs_res