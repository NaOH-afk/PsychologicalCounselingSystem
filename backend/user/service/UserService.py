import os
import random
import smtplib

from common.commonUtil.JWTUtil import create_access_token
from user.dao import UserDao
from email.mime.text import MIMEText
from common.commonUtil import RedisUtil
from user.entity.LoginEntity import VerifyCodeEntity, LoginWithNamePwd
from user.entity.LogoutEntity import LogoutEntity
from user.entity.RegisterEntity import RegisterWithEmailEntity, RegisterWithPasswordEntity

"""
注册通用流程：
    1 取参数
    2 查库
    3 根据用户信息创建token
    4 返回响应信息
"""


# 用户注册1：用户名+邮箱注册，此处【注册后】在前端会请求【发送并验证验证码】从而使用【登录方式1】和签发token
def register_with_username_and_email(registerWithEmailEntity: RegisterWithEmailEntity):
    """
        这个注册方式最后使用验证码登录了，不在这里考虑返回token，
        验证码登录函数会返回token
        该函数只保存用户到DB
    """
    # 该类包含以下两个属性
    username=registerWithEmailEntity.username
    email=registerWithEmailEntity.email

    # 入库
    flag=UserDao.add_user_with_email(username, email)

    if flag==0:
        return {
            'code': 500,
            'msg': '【用户名+邮箱】方式注册失败，该邮箱可能已被注册！',
            'data': None
        }

    return {
        'code': 200,
        'msg': '【用户名+邮箱】方式注册成功，请查收验证码登录！',
        'data': None
    }


# 用户注册2：用户名+邮箱+密码注册，先用明文
def register_with_username_and_pwd(registerWithPasswordEntity: RegisterWithPasswordEntity):
    username=registerWithPasswordEntity.username
    password=registerWithPasswordEntity.password
    email=registerWithPasswordEntity.email

    flag=UserDao.add_user_with_pwd(username, email, password)

    if flag==0:
        return {
            'code': 500,
            'msg': '【用户名+邮箱+密码】方式注册失败，该邮箱可能已被注册！',
            'data': None
        }

    # 获取用户信息
    user=UserDao.get_user_by_email(email)
    user_id=user[0]['user_id']
    username=user[0]['username']
    role=user[0]['role_name']

    # 生成token
    access_token=create_access_token({
        'user_id':user_id,
        'username':username,
        'role':role
    })

    return {
        'code': 200,
        'msg': '【用户名+邮箱+密码】方式注册成功，请查收验证码登录！',
        'data': {
                    'access_token': access_token,
                    'token_type': 'bearer',
                    'user_id': user_id,
                    'username': username,
                    'role': role
        }
    }


# 用户登录2：用户名+密码登录
def login_with_username_and_pwd(loginWithNamePwd: LoginWithNamePwd):
    username=loginWithNamePwd.username
    password=loginWithNamePwd.password

    user=UserDao.get_user_by_username_pwd(username, password)

    if user is None:
        return {
            'code': 500,
            'msg': '用户名或密码错误，请重新输入！',
            'data': None
        }

    # 获取用户信息
    user_id=user[0]['user_id']
    username=user[0]['username']
    role=user[0]['role_name']

    # 生成token
    access_token=create_access_token({
        'user_id':user_id,
        'username':username,
        'role':role
    })

    return {
        'code': 200,
        'msg': '登录成功！',
        'data': {
            'access_token': access_token,
            'token_type': 'bearer',
            'user_id': user_id,
            'username': username,
            'role': role
        }
    }


# 发送验证码
def send_verify_code(email: str):
    res=UserDao.get_user_by_email(email)

    # 如果返回空元组，则该邮箱未注册
    if res==tuple():
        return {
            'code': 500,
            'msg': '该邮箱未注册，请先注册！',
            'data': None
        }

    # username=res[0][1]  # 用户名：元组的情况
    username=res[0]['username']  # 用户名：字典的情况

    # 生成验证码
    code=''
    for i in range(4):
        code+=str(random.randint(0, 9))

    sender=os.getenv('SENDER_EMAIL')
    sender_pwd=os.getenv('SENDER_PWD')
    subject='Your Personal Project Verify Code'
    content=f'Hi {username}, your verify code is {code}, Please use within 600s!'

    # 创建邮件对象——封装信件
    message=MIMEText(content, "plain", "utf-8")
    message['From']=sender
    message['To']=email
    message['Subject']=subject

    try:
         smtp=smtplib.SMTP(
             host=os.getenv('SMTP_HOST'),
             port=int(os.getenv('SMTP_PORT')),
         )
         smtp.starttls()
         smtp.login(sender, sender_pwd)
         smtp.sendmail(sender, email, message.as_string())
         smtp.quit()

         r_conn=RedisUtil.get_redis_conn()
         r_conn.setex(email, 600, code)  # 写入：key-过期时间-value
         RedisUtil.close_redis_conn(r_conn)

         return {
             'code': 200,
             'msg': '验证码发送成功，请注意查收！',
             'data': username
         }

    except Exception as e:
        print(f'发送验证码失败：{e}')
        return {
            'code': 500,
            'msg': '验证码发送失败，请稍后重试！',
            'data': None
        }


# 验证验证码：AKA用户登录2：邮箱+验证码登录
def validate_code(verifyCodeEntity: VerifyCodeEntity):
    print('验证启动')
    email=verifyCodeEntity.email
    code=verifyCodeEntity.code

    print(f'用户传来的email是{email}')
    print(f'用户传来的code是{code}')

    r_conn=RedisUtil.get_redis_conn()
    r_code=str(r_conn.get(email))
    print(f'从redis中获取的code是{r_code}')

    try:
        if r_code is None:
            print(f'验证码是None')
            return {
                'code': 500,
                'msg': '验证码已过期，请重新获取！',
                'data': None
            }
        elif r_code=='':
            print(f'验证码是‘’')
            return {
                'code': 500,
                'msg': '验证码已被使用，请重新获取！',
                'data': None
            }
        elif r_code==code:
            print(f'验证码是{code}')
            # [{'user_id': 1, 'username': 'zz', 'email': '2929359930@qq.com',
            # 'status': 0, 'role_id': 1, 'role_name': 'admin'}]
            # 获取用户信息
            user=UserDao.get_user_by_email(email)
            user_id=user[0]['user_id']
            username=user[0]['username']
            role=user[0]['role_name']

            # 生成token
            access_token=create_access_token({
                'user_id': user_id,
                'username': username,
                'role': role
            })

            # 删除验证码，防止重复使用
            r_conn.delete(email)

            RedisUtil.close_redis_conn(r_conn)

            return {
                'code': 200,
                'msg': '验证码验证成功！',
                'data': {
                    'access_token': access_token,
                    'token_type': 'bearer',
                    'user_id': user_id,
                    'username': username,
                    'role': role
                }
            }
        else:
            print(f'验证码是最后一个else')
            return {
                'code': 500,
                'msg': '验证码错误，请重新输入！',
                'data': None
            }
    except Exception as e:
        print(f"似乎有什么问题：{e}")
        return {
            'code': 500,
            'msg': '验证码验证失败，请稍后重试！',
            'data': None
        }


# 用户登出
def logout(logoutEntity: LogoutEntity):
    user_id=logoutEntity.user_id

    try:
        r_conn=RedisUtil.get_redis_conn()
        r_conn.delete(user_id)
        RedisUtil.close_redis_conn(r_conn)
        return {
            'code': 200,
            'msg': '用户已登出！',
            'data': None
        }

    except Exception as e:
        print(f'删除Token失败：{e}')
        return {
            'code': 500,
            'msg': '用户登出失败，请稍后重试！',
            'data': None
        }





if __name__ == '__main__':
    # 生成验证码
    code=''
    for i in range(4):
        code+=str(random.randint(0, 9))

    print(type(code))
