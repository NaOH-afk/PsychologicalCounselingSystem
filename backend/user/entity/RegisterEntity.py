"""
    注册实体类
        1 用户名+邮箱注册
        2 用户名+邮箱+密码注册
"""

from pydantic import BaseModel, Field

# 用户名+邮箱注册实体类
class RegisterWithEmailEntity(BaseModel):
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")


# 用户名+邮箱+密码注册实体类
class RegisterWithPasswordEntity(RegisterWithEmailEntity):
    """
        继承：用户名+邮箱注册实体类
    """
    password: str = Field(..., description="密码")