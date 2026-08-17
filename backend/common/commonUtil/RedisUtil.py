"""
    链接Redis和关闭
"""
import os
import redis

from dotenv import load_dotenv

load_dotenv()

# 获取Redis连接
def get_redis_conn():
    conn=redis.Redis(
        host=os.getenv('REDIS_HOST'),
        port=int(os.getenv('REDIS_PORT')),
        db=int(os.getenv('REDIS_DB')),
        password=os.getenv('REDIS_PASSWORD'),
        # 如果Redis无法存储数据，添加protocol=2
        protocol = 2,
        # 使Redis返回的数据是字符串而不是字节
        decode_responses = True
    )
    return conn

# 关闭Redis连接
def close_redis_conn(conn):
    conn.close()