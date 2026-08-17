import json

from fastapi import APIRouter, Depends
from starlette.responses import StreamingResponse

from chat.service import ChatService
from common.commonUtil.JWTUtil import get_current_user, verify_token

# 聊天子路由
chat_router = APIRouter()


# 方式1：直接在请求参数中传递token，这样不安全
# @chat_router.get("/chat")
# def chat(
#         question: str, username: str, historyId: int,
#         token: str,  # token放在请求参数中传递，这样不安全
# ):
#     # 验证Token
#     payload=verify_token(token)
#     if payload['username']!=username:
#         return {
#             'code': 401,
#             'msg': '无权访问!',
#             'data': None
#         }
#
#     pass


# 方式2：
@chat_router.get("/chat")
def chat(
        question: str, username: str, historyId: int,
        current_user: dict=Depends(get_current_user)
):
    # 判断用户权限
    if current_user['username']!=username:
        return {
            'code': 401,
            'msg': '无权访问!',
            'data': None
        }

    # SSE流式响应
    def generator():
        for chunk in ChatService.chat(question, username, historyId):
            # yield f'data: {json.dumps({'content': chunk})}\n\n'格式
            yield f'data:{json.dumps({'content': chunk})}\n\n'
        yield f'data:{json.dumps({'content': '[--DONE--]'})}\n\n'  # 结束符需和前端保持一致

    # 流式响应
    return StreamingResponse(
        content=generator(),
        media_type='text/event-stream'
    )
