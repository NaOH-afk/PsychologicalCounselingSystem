from common.commonUtil import MySQLUtil


# 添加用户函数：用户名+邮箱
def add_user_with_email(username, email):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        # 数据库端已经设置email唯一【unique】，不用在后端检验唯一性
        sql_user="insert into users (username, email) values (%s,%s)"
        sql_user_role="insert into user_role (user_id) values (%s);"

        cur.execute(sql_user, [username, email])  # 插入用户信息
        user_id = cur.lastrowid
        cur.execute(sql_user_role, [user_id])  # 插入用户角色信息

        conn.commit()  # 提交事务
        return user_id
    except Exception as e:
        conn.rollback()  # 回滚事务
        print(f"【用户名+邮箱】方式添加用户失败：{e}")
        return 0

    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 添加用户函数：用户名+邮箱+密码
def add_user_with_pwd(username, email, password):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        sql_user="INSERT INTO users (username, email, password) VALUES (%s, %s, %s);"
        sql_user_role="INSERT INTO user_role (user_id) VALUES (%s);"

        cur.execute(sql_user, [username, email, password])  # 插入用户信息
        user_id = cur.lastrowid
        cur.execute(sql_user_role, [user_id])  # 插入用户角色信息

        conn.commit()
        return user_id
    except Exception as e:
        print(f"【用户名+邮箱+密码】方式添加用户失败：{e}")
        conn.rollback()
        return 0

    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 通过邮箱获取用户信息函数
def get_user_by_email(email):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    sql="SELECT u.user_id, u.username, u.email, u.status, r.role_id, r.role_name \
    FROM users u \
    LEFT JOIN user_role ur ON u.user_id = ur.user_id \
    LEFT JOIN role r ON ur.role_id = r.role_id \
    WHERE u.email = %s"

    cur.execute(sql, [email])
    res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)
    return res


# 通过用户名+密码获取用户信息函数
def get_user_by_username_pwd(username, password):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    sql="SELECT u.user_id, u.username, u.email, u.status, r.role_id, r.role_name \
    FROM users u \
    LEFT JOIN user_role ur ON u.user_id = ur.user_id \
    LEFT JOIN role r ON ur.role_id = r.role_id \
    WHERE u.username = %s AND u.password = %s"

    cur.execute(sql, [username, password])
    res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)
    return res



if __name__ == '__main__':
    res=get_user_by_email('2929359930@qq.com')
    print(res)
    print(res[0]['username'])

    # 字典的情况
    # [{'user_id': 1, 'username': 'zz', 'email': '2929359930@qq.com', 'password': None, 'create_time': datetime.datetime(2026, 7, 30, 11, 29, 30)}]



    # 以下是元组的情况
    # print(res[0][1])  # 是username
    # # ((1, 'zz', '2929359930@qq.com', None, datetime.datetime(2026, 7, 30, 11, 29, 30)),) tuple


