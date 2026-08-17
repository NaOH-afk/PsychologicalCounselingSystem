"""
    路由层、控制层：鉴权要发生在这里，不是在service层
"""

from fastapi import APIRouter, Depends

from common.commonUtil.JWTUtil import get_current_user
from history.entity.RenameConversationEntity import RenameConversationEntity
from history.entity.SaveConversationEntity import SaveConversationEntity
from history.entity.TopConversationEntity import TopConversationEntity
from history.service import HistoryService

# 历史子路由
history_router=APIRouter()


# 查询左侧历史记录列表函数
@history_router.get('/queryHistoryMenu')
def query_history_menu(
        username: str,
        current_user: dict=Depends(get_current_user),
):
    if current_user['username']!=username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.query_history_menu(username)


# 查询一条历史记录详情函数
@history_router.get('/queryHistoryDetail')
def query_history_detail(
        username: str, historyId: int,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username']!=username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.query_history_detail(historyId, username)


# 模糊查询函数
@history_router.get('/searchConversationContent')
def search_conversation_content(
        username: str, keyword: str,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username'] != username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.search_conversation_content(username, keyword)


# 置顶历史记录列表函数：需要登录
@history_router.put('/topConversationRecord')
def top_conversation_record(
        topConversationEntity: TopConversationEntity,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username']!=topConversationEntity.username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.top_conversation_record(topConversationEntity)


# 取消历史记录置顶函数：需要登录
@history_router.put('/cancelTopConversationRecord')
def cancel_top_conversation_record(
        topConversationEntity: TopConversationEntity,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username']!=topConversationEntity.username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.cancel_top_conversation_record(topConversationEntity)


# 删除历史记录函数：需要登录
@history_router.delete('/deleteConversationRecord')
def delete_conversation_record(
        username: str, historyId: int,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username']!=username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.delete_conversation_record(historyId, username)


# 保存当前对话记录函数
@history_router.post('/saveConversationResult')
def save_conversation_result(
        saveConversationEntity: SaveConversationEntity,
        current_user: dict=Depends(get_current_user)
):
    if current_user['username']!=saveConversationEntity.username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.save_conversation_result(saveConversationEntity)


# 重命名对话主题函数
@history_router.put('/renameConversationTopic')
def rename_conversation_topic(
        renameConversationEntity: RenameConversationEntity,
        current_user: dict = Depends(get_current_user),
):
    if current_user['username'] != renameConversationEntity.username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }
    return HistoryService.rename_conversation_topic(renameConversationEntity)