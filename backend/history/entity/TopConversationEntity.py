
from pydantic import BaseModel, Field

# 置顶历史记录列表参数类
class TopConversationEntity(BaseModel):
    historyId: int = Field(..., description="历史记录ID")
    username: str = Field(None, description="用户名")  # 可选参数，默认None，因为实际上用户名没啥用