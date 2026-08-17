import uvicorn as uv

from fastapi import FastAPI
from contextlib import asynccontextmanager  # 启动项目和关闭项目分别执行一些内容

from chat.controller.ChatController import chat_router
from history.controller.HistoryController import history_router
from user.controller.UserController import user_router


# 生命周期函数
@asynccontextmanager
async def start_end_run(app):
    """项目启动和关闭时执行一些代码"""
    print("项目启动")
    yield
    print("项目关闭")

# ------------------------------------ #

# 创建FastAPI实例对象APP，传入生命周期函数
app = FastAPI(lifespan=start_end_run)


# 用户接口路由【UserController】
app.include_router(router=user_router, prefix="/user", tags=["users"])

# 历史接口路由【HistoryController】
app.include_router(router=history_router, prefix="/history", tags=["history"])

# 聊天接口路由【ChatController】
app.include_router(router=chat_router, prefix="/chat", tags=["chat"])



# ------------------------------------ #

# 静态资源放行
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")

# 跨域配置
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8080", "http://localhost:8080"],  # 允许跨域的客户端域名列表
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


if __name__ == '__main__':
    uv.run(
        app="main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )