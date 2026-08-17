"""
    保存当前对话实体类
"""

from pydantic import BaseModel, Field


class SaveConversationEntity(BaseModel):
    question: str=Field(..., description="问题")
    answer: str=Field(..., description="答案")
    username: str=Field(..., description="用户名")
    parentId: int = Field(..., description="父对话ID")