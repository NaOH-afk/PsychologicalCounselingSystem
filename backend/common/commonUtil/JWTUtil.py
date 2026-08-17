import os
from typing import Annotated

from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta

from fastapi import HTTPException, status, Depends, Header
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext

from common.commonUtil import RedisUtil

load_dotenv()


# 创建Token函数：包装数据可能需要修改
def create_access_token(data: dict)-> str:
    cp_data=data.copy()

    expire=datetime.now(timezone.utc)+timedelta(minutes=int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES')))

    cp_data.update({
        'exp': expire,
        'iat': datetime.now(timezone.utc),
        'user_id':data.get('user_id'),
        'username':data.get('username'),
        'role': data.get('role')
    })

    access_token=jwt.encode(
        cp_data,
        key=os.getenv('SECRET_KEY'),
        algorithm=os.getenv('ALGORITHM')
    )

    # 保存Token到Redis库
    r_conn=RedisUtil.get_redis_conn()
    r_conn.setex(f'{data.get("user_id")}', int(os.getenv('VALID_LAST_TIME')), access_token)  # 入库：键-有效时间-值
    RedisUtil.close_redis_conn(r_conn)

    return access_token


# 验证Token函数
def verify_token(token: str)->dict:
    try:
        payload=jwt.decode(
            token,
            key=os.getenv('SECRET_KEY'),
            algorithms=os.getenv('ALGORITHM')
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token过期或无效"
        )


# 获取Token的位置
oauth2_scheme=OAuth2PasswordBearer(tokenUrl='/login')


# 获取当前用户函数：参数token自动获取，无需手动传递
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)])->dict:
    payload=verify_token(token)  # payload是个字典

    # 自定义认证异常类
    creditials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="凭据无效",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if payload is None:
        raise creditials_exception

    return payload


# 验证角色类型函数
def is_allowed_roles(*allowed_roles: list):
    def user_is_allowed_roles(authorization: str=Header(None)):
        token=authorization.split(' ')[1]

        current_user=get_current_user(token)

        if current_user['role'] in allowed_roles:
            return current_user
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无权访问"
            )
    return user_is_allowed_roles


# 暂未做密码加密


# 创建CryptContext对象
crypt_context=CryptContext(
    schemes=['bcrypt'],
    deprecated='auto',
)


# 密码加密函数
def hash_password(password: str) -> str:
    return crypt_context.hash(password)

# 验证密码函数
def verify_password(password: str, hashed_password: str) -> bool:
    return crypt_context.verify(password, hashed_password)