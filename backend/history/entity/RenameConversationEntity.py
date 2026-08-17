
from pydantic import BaseModel, Field


class RenameConversationEntity(BaseModel):
    historyId: int=Field(..., description='父对话ID')
    topic: str=Field(..., description="新话题")
    username: str=Field(..., description="用户名")