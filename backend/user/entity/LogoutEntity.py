
from pydantic import BaseModel, Field

class LogoutEntity(BaseModel):
    user_id: str = Field(..., description="用户ID")