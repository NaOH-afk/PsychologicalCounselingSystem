import os
import pymysql

from dotenv import load_dotenv

load_dotenv()


# 获取MySQL连接
def get_mysql_conn():
    conn=pymysql.connect(
        host=os.getenv('MYSQL_HOST'),
        port=int(os.getenv('MYSQL_PORT')),  # 需要转换为int类型，否则飘黄
        user=os.getenv('MYSQL_USER'),
        password=os.getenv('MYSQL_PASSWORD'),
        database=os.getenv('MYSQL_DATABASE'),
        charset=os.getenv('MYSQL_CHARSET'),
        # 以字典的方式返回查询结果
        cursorclass=pymysql.cursors.DictCursor
    )

    return conn


# 关闭MySQL连接
def close_mysql_conn(cur, conn):
    cur.close()
    conn.close()