from common.commonUtil import TopicUtil
from history.dao import HistoryDao
from history.entity.RenameConversationEntity import RenameConversationEntity
from history.entity.SaveConversationEntity import SaveConversationEntity
from history.entity.TopConversationEntity import TopConversationEntity


# 查询左侧历史记录列表函数
def query_history_menu(username: str):
    history_res=HistoryDao.get_menu_history_by_username(username)
    # 样子：[{'history_id': 1, 'question': '你好', 'created_time': datetime.datetime(...), 'is_pinned': 0, 'pinned_time': None},...]

    # 前端渲染需要：historyId, title, time, active, is_pinned, pinned_time
    history_menu=[]
    for hist in history_res:
        history_menu.append({
            'historyId': hist['history_id'],
            'title': hist['topic'] if hist['topic']!='' else hist['question'],  # 兼容没有之前主题的对话
            'time': hist['created_time'].strftime('%Y-%m-%d %H:%M:%S'),
            'active': False,
            'isPinned': hist['is_pinned'],
            'pinned_time': hist['pinned_time']
        })
    return {
        'code': 200,
        'msg': '查询历史记录菜单成功!',
        'data': history_menu
    }


# 查询一条历史记录详情函数：使用historyId查询，用户名貌似没啥用
def query_history_detail(historyId: int, username: str=None):

    history_res=HistoryDao.get_detail_history_by_id(historyId)
    # 样子：[{'question': '你好', 'answer': '你好，我是个人AI助手'},...]

    # 前端渲染需要：role, content，排列方式是一问一答即一个user question，一个assistant answer
    # 一问一答
    history_list=[]
    for hist in history_res:
        history_list.append({
            'role': 'user',
            'content': hist['question'],
            'history_id': hist['history_id']
        })
        history_list.append({
            'role': 'assistant',
            'content': hist['answer'],
            'history_id': hist['history_id']
        })

    return {
        'code': 200,
        'msg': '查询历史记录详情成功!',
        'data': history_list
    }


# 模糊查询函数
def search_conversation_content(username: str, keyword: str):
    query_res=HistoryDao.search_history_by_keyword(username, keyword)
    # 样子：[{'history_id': 8, 'question': '为什么叫鹅企', 'answer': '因为我不是企鹅', 'created_time': datetime.datetime(2026, 8, 4, 11, 17, 28)},...]

    if query_res==[]:
        return {
            'code': 200,
            'msg': '暂无记录!',
            'data': []
        }

    # 前端渲染需要：historyId、question、answer、time
    query_list=[]
    for que in query_res:
        query_list.append({
            # 需要用到parent_id，才能查出完整的对话
            'historyId': que['history_id'] if que['parent_id']==0 else que['parent_id'],
            'question': que['question'],
            'answer': que['answer'],
            'time': que['created_time'].strftime('%Y-%m-%d %H:%M:%S'),
        })

    return {
        'code': 200,
        'msg': '查询成功!',
        'data': query_list
    }


# 置顶历史记录列表函数：使用historyId置顶，用户名貌似没啥用
def top_conversation_record(topConversationEntity: TopConversationEntity):
    historyId=topConversationEntity.historyId
    username=topConversationEntity.username

    flag=HistoryDao.top_history_by_id(historyId, username)

    if flag==0:
        return {
            'code': 500,
            'msg': '置顶历史记录失败!',
            'data': None
        }
    else:
        return {
            'code': 200,
            'msg': '置顶历史记录成功!',
            'data': None
        }


# 取消历史记录置顶函数
def cancel_top_conversation_record(topConversationEntity: TopConversationEntity):
    historyId=topConversationEntity.historyId
    username=topConversationEntity.username

    flag=HistoryDao.cancel_top_history_by_id(historyId, username)

    if flag==0:
        return {
            'code': 500,
            'msg': '取消置顶失败!',
            'data': None
        }
    else:
        return {
            'code': 200,
            'msg': '取消置顶成功!',
            'data': None
        }


# 删除历史记录函数【逻辑删除】
def delete_conversation_record(historyId: int, username: str=None):

    flag=HistoryDao.delete_history_by_id(historyId, username)

    if flag==0:
        return {
            'code': 500,
            'msg': '删除历史记录失败!',
            'data': None
        }
    else:
        return {
            'code': 200,
            'msg': '删除历史记录成功!',
            'data': None
        }


# 保存当前对话函数：保存【对话主题】和【对话内容】
def save_conversation_result(saveConversationEntity: SaveConversationEntity):
    question=saveConversationEntity.question
    answer=saveConversationEntity.answer
    username=saveConversationEntity.username
    parentId=saveConversationEntity.parentId

    # 新对话：前端传递的parentId=currentChatId=0
    if parentId==0:
        # 给新对话取一个聊天主题
        topic = TopicUtil.get_chat_topic(question)
        history_id=HistoryDao.save_current_conversation(question, answer, username, parentId, topic)

    # 否则是旧对话继续聊
    else:
        history_id = HistoryDao.save_current_conversation(question, answer, username, parentId)

    if history_id==0:
        return {
            'code': 500,
            'msg': '保存当前对话失败!',
            'data': None
        }
    else:
        return {
            'code': 200,
            'msg': '保存当前对话成功!',
            'data': history_id
        }


# 重命名对话主题函数
def rename_conversation_topic(renameConversationEntity: RenameConversationEntity):
    historyId=renameConversationEntity.historyId
    topic=renameConversationEntity.topic
    username=renameConversationEntity.username

    flag=HistoryDao.rename_conversation_topic(historyId, topic, username)

    if flag==0:
        return {
            'code': 500,
            'msg': '重命名对话主题失败!',
            'data': None
        }
    else:
        return {
            'code': 200,
            'msg': '重命名对话主题成功!',
            'data': None
        }




if __name__ == '__main__':
    # 查询左侧历史记录列表测试
    # print(query_history_menu('zz'))

    # 查询详细对话记录测试
    # print(query_history_detail(1))

    # 短期记忆：查询出最新的3轮对话【问-答】作为短期记忆参考
    # 查询详细对话的样子
    # {'code': , 'msg': '',
    #  'data': [{'role': 'user', 'content': '你好'}, {'role': 'assistant', 'content': ''},
    #           {'role': 'user', 'content': '介绍一下北极'}, {'role': 'assistant', 'content': ''},
    #           {'role': 'user', 'content': '南极有企鹅吗'}, {'role': 'assistant', 'content': ''},
    #           {'role': 'user', 'content': '你好，你是谁？'}, {'role': 'assistant', 'content': ''}]}
    query_list=query_history_detail(1)['data']
    # print(f'完整：{query_list}')

    print(len(query_list))

    # 取出最新3轮对话
    # last_3_list=query_list[-6:]
    # print(f'最新3轮：{last_3_list}')

    # 构造成【问-答】格式
    # q_a_list=[]
    # i=0
    # for msg in query_list[-6:]:
    #     if msg['role']=='user':
    #         i += 1
    #         q_a_list.append({
    #             f'问题{i}': msg['content'],
    #         })
    #     else:
    #         q_a_list.append({
    #             f'回答{i}': msg['content'],
    #         })
    #
    # for i in q_a_list:
    #     print(i)