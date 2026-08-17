import json

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

from chat.util.Prompt import NO_PSYCHOLOGY_PROMPT, PSYCHOLOGY_PROMPT
from common.commonUtil import IntentionUtil, BM25Util, RRFUtil, LongMemoryUtil
from common.loadUtil import LoadQwenLLM, LoadReranker, LoadChroma
from history.dao import HistoryDao
from history.service import HistoryService

# 全局变量
SHORT_MEMORY_ROUND=6  # 短期记忆默认保存对话次数【3轮6次】


# 基于【RAG+意图路由+向量检索+BM25+RRF融合+重排序+多轮对话】的流式对话函数
# 短期记忆：记忆最新的3轮对话【问-答】
def chat(question, username, historyId):
    """
        流式对话函数：
        1 初始化各模型、库等：LLM、Reranker、Embedding、Chroma
        2 构造提示词对象，使用template构造prompt
        3 向量检索
        4 打印召回
        5 重排序函数
            1 取出问题、历史、召回文档
            2 取出召回文档的纯文本
            3 构造（ques，docs）对
            4 调用重排序模型计算相似度
            5 链接索引排序
            6 取出前k个文档
        6 QA链
        7 调用
    """
    # 初始化各模型、库等
    llm=LoadQwenLLM.load_qwen_llm()
    # embedding=LoadEmbeddingModel.load_embedding_model()
    reranker=LoadReranker.load_reranker()
    vector_db=LoadChroma.get_chroma_conn()

    # 记忆：判断是否是新对话，是新对话不查历史记录；否则查记录
    short_part = ''
    long_part = ''

    # 如果是新对话：无历史，不记忆
    if historyId==0:
        history=[]
        memory_part = '\n'.join(part for part in [short_part, long_part] if part)
    # 新对话：有历史，则记忆
    else:
        # 保存长期+短期记忆
        history = []

        # 保存短期记忆需要的历史记录字符串
        short_memory_content = ''

        # 保存长期记忆需要的历史记录字符串
        # long_memory_content = ''

        # 查询历史记录且取出对话列表
        history_list_db=HistoryService.query_history_detail(historyId, username)['data']

        # 如果不超过3轮，则保存所有记录
        if len(history_list_db)<SHORT_MEMORY_ROUND:
            all_history=history_list_db

            i=0
            for msg in all_history:  # 保存格式：【一问一答：问-答】
                if msg.get('role')=='user':
                    i += 1
                    short_memory_content+=f'问题{i}: {msg.get('content')}\n'
                if msg.get('role') == 'assistant':
                    short_memory_content+=f'回答{i}: {msg.get('content')}\n'

            short_part=f'短期记忆内容：{short_memory_content}' if short_memory_content else ''
            memory_part = '\n'.join(part for part in [short_part, long_part] if part)

        # 如果超过3轮：短期记忆只保留3轮，长期记忆保存之前所有
        else:
            # 样子：[{'summary': 'test', 'last_history_id': 2, 'updated_time': datetime.datetime(2026, 8, 13, 19, 43, 21)}]
            memory_rows=HistoryDao.get_long_memory(username, historyId)

            # 查询已经总结的内容和总结到的位置
            if memory_rows:
                old_summary=memory_rows[0].get('summary', '')
                last_history_id=memory_rows[0].get('last_history_id', 0)
            else:
                old_summary=''
                last_history_id=0

            # 长期记忆：调用大模型总结，从【第1轮】对话-->【最新3轮】对话之前
            old_history=history_list_db[:-SHORT_MEMORY_ROUND]

            # 需要总结的对话【原记录】：总结过的对话不需要再总结：【---总结过的---|---未总结的---|---短期记忆---】
            need_to_summary = [msg for msg in old_history if msg.get('history_id', 0)>last_history_id]

            # 没有待总结新片段，则不总结，直接使用【旧摘要】
            if not need_to_summary:
                long_part=f'长期记忆内容：{old_summary}' if old_summary else ''
            # 否则有【待总结新文本】，拼接文本
            else:
                # 拼接【待总结新片段】
                long_memory_content=''
                i=j=0
                for msg in need_to_summary:
                    if msg.get('role') == 'user':
                        i += 1
                        long_memory_content += f'问题{i}: {msg.get('content')}\n'
                    if msg.get('role') == 'assistant':
                        j += 1
                        long_memory_content += f'回答{j}: {msg.get('content')}\n'

                # 拼接【旧摘要】+【待总结新片段】
                old_summery_and_new_content=(
                    f'上一次长期记忆：\n{old_summary if old_summary else "无"}\n\n'
                    f'待总结的新对话：\n{long_memory_content}'
                )

                # 调用大模型【总结新摘要】
                long_memory_summary = LongMemoryUtil.get_long_memory_summary(old_summery_and_new_content)

                # 成功总结，则保存【新摘要和最新对话位置id】
                if long_memory_summary:
                    long_part = f'长期记忆内容：{long_memory_summary}' if long_memory_summary else ''

                    # 最新的当前总结到的位置
                    new_last_history_id = need_to_summary[-1].get('history_id')

                    # 保存数据库
                    HistoryDao.save_long_memory(username, historyId, long_memory_summary, new_last_history_id)
                # 否则，则使用【旧摘要】，不更新id
                else:
                    long_part=f'长期记忆内容：{old_summary}' if old_summary else ''


            # # 如果没有历史记录，则不进行总结
            # if not old_history:
            #     long_part=''
            # else:
            #     # 保存最后一次总结的对话id，作为下一次总结的起点
            #     last_history_id=old_history[-1].get('history_id')
            #
            #     for msg in old_history:
            #         if msg.get('role') == 'user':
            #             i += 1
            #             long_memory_content += f'问题{i}: {msg.get('content')}\n'
            #         if msg.get('role') == 'assistant':
            #             j += 1
            #             long_memory_content += f'回答{j}: {msg.get('content')}\n'
            #
            #     # 有内容才进行总结
            #     if long_memory_content:
            #         messages=[
            #             {'role': 'system', 'content': LONG_MEMORY_PROMPT},
            #             {'role': 'user', 'content': long_memory_content}
            #         ]
            #
            #         long_memory_summary=json.loads(llm.invoke(messages).content)['summary']
            #
            #         # 保存长期记忆摘要
            #         # history.append({'role': 'system', 'content': f'长期记忆内容：{long_memory_summary}'})
            #         long_part=f'长期记忆内容：{long_memory_summary}' if long_memory_summary else ''
            #
            #         # 保存数据库
            #         HistoryDao.save_long_memory(username, historyId, long_memory_summary, last_history_id)


            # 短期记忆：完整记忆最新的3轮对话【问-答】，不总结
            latest_three_history = history_list_db[-SHORT_MEMORY_ROUND:]
            i=0
            for msg in latest_three_history:
                if msg.get('role')=='user':
                    i += 1
                    short_memory_content+=f'问题{i}: {msg.get('content')}\n'
                if msg.get('role') == 'assistant':
                    short_memory_content+=f'回答{i}: {msg.get('content')}\n'


            # 保存短期记忆内容
            # history.append({'role': 'system', 'content': f'短期记忆内容：{short_memory_content}'})
            short_part = f'短期记忆内容：{short_memory_content}' if short_memory_content else ''
            memory_part='\n'.join(part for part in [short_part, long_part] if part)


# 短期记忆：Redis、向量库

    # 判断【心理问题】意图
    is_psychology=IntentionUtil.recognize_user_intention(question)

    # 【闲聊】如果不是心理问题，则直接调用大模型回复，不进行RAG检索等
    if not is_psychology:
        # 提示词加的位置有问题，如果有历史记录会append在它前后，后续调整；【现在没问题了】
        history.append({'role': 'system', 'content': NO_PSYCHOLOGY_PROMPT})

        # 如果有记忆内容，则添加到历史上下文
        if memory_part:
            history.append({'role': 'system', 'content': memory_part})

        history.append({'role': 'user', 'content': question})

        # 【闲聊】直接调用大模型回复
        for chunk in llm.stream(history):
            if chunk.content:
                yield chunk.content
        return

    history=memory_part

    # 如果是心理问题，进行RAG检索等
    # 系统提示词
    template=PSYCHOLOGY_PROMPT

    # 构造提示词对象
    prompt=PromptTemplate(
        template=template,
        input_variables=["context", "history", "question"],
    )

    # 向量检索器，k=5，后续可以改为10
    vector_retriever = vector_db.as_retriever(search_kwargs={'k': 10})


    def print_recall(title, docs):
    # def print_recall(docs):
        print(f"{title}-召回:")
        print("------------------------------ 粗排 ------------------------------")
        for doc in docs:
            print(doc)
            print("-" * 50)

        # 调用了该函数记得返回，否则报NoneType错误
        return docs


    # 综合检索器
    def retriever_mixed():
        vector_res=vector_retriever.invoke(question)
        print_recall("向量检索", vector_res)

        # 创建BM25对象、执行检索
        # bm25, docs=BM25Util.create_bm25(vector_db)
        bm25, docs=BM25Util.get_bm25(vector_db)
        bm25_res=BM25Util.bm25_search(bm25, docs, question, k=10)  # 实测时改为k=10，平时可以改为k=5
        print_recall("BM25检索", bm25_res)

        # RRF融合
        rrf_res=RRFUtil.rrf(vector_res, bm25_res)

        return rrf_res


    # 重排序函数
    def reranker_func(data):
        print("------------------------------ 精排 ------------------------------")
        origin_docs=data['context']
        origin_ques=data['question']
        origin_hist=data['history']

        # 取出召回文档的纯文本
        docs_list=[]
        for doc in origin_docs:
            docs_list.append(doc.page_content)

        # 构造（ques，docs）对作为重排序模型的input
        inputs=[(origin_ques, doc) for doc in docs_list]

        # 调用重排序模型计算相似度
        origin_scores=reranker.compute_score(inputs)

        # 链接索引
        scores_list=[{index: round(sc, 4)} for index, sc in enumerate(origin_scores)]

        # 排序
        scores_list.sort(key=lambda x: list(x.values())[0], reverse=True)
        print(f'排序后：{scores_list}')

        # 找原文档
        docs_res=[]
        k=1
        for item in scores_list[:5]:
            for i in item.keys():
                print(f'第{k}文档：{docs_list[i]}')
                docs_res.append(docs_list[i])
            k+=1

        return {
            'context': str(docs_res),  # 要转str
            'history': str(origin_hist),
            'question': origin_ques
        }


    qa_chain=(
        RunnableParallel(
            {
                'context': RunnableLambda(lambda _: retriever_mixed()),
                'history': RunnableLambda(lambda _: history),
                'question': RunnablePassthrough(),
            }
        )
        | RunnableLambda(reranker_func)
        | prompt
        | llm
        | StrOutputParser()
    )

    for chunk in qa_chain.stream(question):
        yield chunk
