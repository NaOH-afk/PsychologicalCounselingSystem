# txt、word、pdf、excel等构建知识库

import os
import json
import pandas as pd

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from common.loadUtil.LoadEmbeddingModel import load_embedding_model

load_dotenv()

# SoulChat数据集
dataset_path1='D:\\workspace\\feifan\\personal_proj\\psychologyDataset\\SoulChatCorpus\\SoulChatCorpus-sft-multi-Turn.json'

# 路径：建议使用
# os
# pathLib


# 保存路径
save_path='D:\\workspace\\feifan\\personal_proj\\psychologyDataset\\soulchat.csv'

# with open(dataset_path1, 'r', encoding='utf-8') as f:
#     data1=json.load(f)


# # 长这样：{'id': 0, 'topic': '...', 'messages': [{'role': 'user', 'content': '...'}, {'role': 'assistant', 'content': '...'}, ...]}
# # 需要拿到messages列表，然后再拿到assistant的content字段
# # 纯文本列表1：来源SoulChat
# texts=[]
# seen=set()  # 去重集合：存放已经看到过的文本
# for item in data1[:20000]:  # 数据太多打不开，最多先取20000条吧
#     # print(item['messages'])
#     for msg in item.get('messages',[]):
#         # if msg.get('role')=='assistant' and msg.get('content')!='':
#         #     texts.append(msg['content'].strip())  # 添加文本
#         #     # print(msg['content'])
#         # 不是assistant的跳过
#         if msg.get('role')!='assistant':
#             continue
#         # 是assistant的，但是内容为空的跳过
#         content=msg.get('content').strip()
#         if len(content)<50:
#             continue
#         # 是assistant的，但是内容存过的跳过【去重】
#         if content in seen:
#             continue
#
#         seen.add(content)
#         texts.append(content)
#
#         # 取20000条，跳出循环
#         if len(texts)>=20000:
#             break
#
#     if len(texts) >= 20000:
#         break
#
# # 使用drop_duplicates去除重复的文本，并保存到csv文件
# # pd.DataFrame({'text': texts}).drop_duplicates().to_csv(
# pd.DataFrame({'text': texts}).to_csv(
#     save_path,
#     index=False,
#     encoding='utf-8'
# )


vector_db_path=os.getenv('CHROMA_PATH')
collection_name=os.getenv('COLLECTION_NAME')

df=pd.read_csv(save_path)

data_list=df['text'].tolist()

# print(data_list)

documents=[Document(page_content=text, metadata={'source': dataset_path1}) \
           for text in data_list]

try:
    Chroma.from_documents(
        documents=documents,
        embedding=load_embedding_model(),
        persist_directory=vector_db_path,
        collection_name=collection_name,
        collection_metadata={'hnsw:space': 'cosine'}
    )
    print('存入向量库成功！')
except Exception as e:
    print(f'存入失败：{e}')


# 分块策略：有哪些
# 创建向量库：使用方法、常见向量库
# 向量库的操作方法