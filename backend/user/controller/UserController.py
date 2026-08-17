"""
    控制层、路由层：用户相关的路由
"""


from fastapi import FastAPI, APIRouter, Depends

from common.commonUtil.JWTUtil import get_current_user
from user.entity.LoginEntity import VerifyCodeEntity, LoginWithNamePwd
from user.entity.LogoutEntity import LogoutEntity
from user.service import UserService

from user.entity.RegisterEntity import RegisterWithEmailEntity, RegisterWithPasswordEntity

# 创建子路由对象
user_router=APIRouter()


# 注册路由：可以有：1 用户名+邮箱注册，验证码注册，2 用户名+邮箱+密码注册，登录
# 先做用户名+邮箱+验证码注册，后续做2
# 注册子路由：用户名+邮箱+验证码注册
@user_router.post('/registerWithEmail')
def register_with_username_and_email(registerWithEmailEntity: RegisterWithEmailEntity):
    return UserService.register_with_username_and_email(registerWithEmailEntity)


# 注册子路由：用户名+邮箱+密码注册
@user_router.post('/registerWithPwd')
def register_with_username_and_pwd(registerWithPasswordEntity: RegisterWithPasswordEntity):
    return UserService.register_with_username_and_pwd(registerWithPasswordEntity)


# 登录路由：可以有：1 用户名+密码登录，2 邮箱+验证码登录
# 登录子路由：用户名+密码登录
@user_router.post('/loginWithPwd')
def login_with_username_and_pwd(loginWithNamePwd: LoginWithNamePwd):
    return UserService.login_with_username_and_pwd(loginWithNamePwd)


# 发送验证码路由
@user_router.get('/sendVerifyCode')
def send_verify_code(email: str):
    return UserService.send_verify_code(email)


# 验证验证码路由：邮箱+验证码登录
@user_router.post('/validateCode')
def validate_code(verifyCodeEntity: VerifyCodeEntity):
    return UserService.validate_code(verifyCodeEntity)


# 登出路由：需要登录
@user_router.post('/logout')
def logout(
        logoutEntity: LogoutEntity,
        # current_user: dict=Depends(get_current_user)
):
    return UserService.logout(logoutEntity)