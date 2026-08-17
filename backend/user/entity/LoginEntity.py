
from pydantic import BaseModel, Field

# 验证码实体类：用户注册或登录时，发送验证码的实体类
# 用于邮箱+验证码登录
class VerifyCodeEntity(BaseModel):
    email: str = Field(..., description="邮箱")
    code: str = Field(..., description="验证码")


# 用户名密码实体：用于用户名+密码登录
class LoginWithNamePwd(BaseModel):
    username: str=Field(..., description='用户名')
    password: str = Field(..., description="密码")