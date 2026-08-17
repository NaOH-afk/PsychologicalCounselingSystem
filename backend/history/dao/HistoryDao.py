from common.commonUtil import MySQLUtil


# 查询左侧历史记录函数：使用用户名查询，数据库规定了username唯一【unique】才能只使用username
def get_menu_history_by_username(username: str):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    # 查询未逻辑删除的父对话记录
    sql="SELECT history_id, topic, question, created_time, is_pinned, pinned_time \
    FROM history \
    WHERE username=%s AND parent_id=0 AND is_deleted=0"

    cur.execute(sql, [username])
    history_res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)

    return history_res


# 查询一条历史记录详情函数：使用historyId查询，用户名貌似没啥用，就不传了
def get_detail_history_by_id(historyId):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    # 查询未逻辑删除的详细对话记录
    sql=("SELECT question, answer, history_id \
    FROM history \
    WHERE is_deleted=0 \
    AND (history_id=%s OR parent_id=%s) \
    ORDER BY history_id ASC")

    cur.execute(sql, [historyId, historyId])
    history_res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)

    return history_res


# 模糊查询函数：有点bug，查询出的结果只包含1个对话。解决了，使用paren_id
def search_history_by_keyword(username, keyword):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    sql="SELECT history_id, question, answer, created_time, parent_id \
    FROM history \
    WHERE username = %s AND is_deleted = 0 \
    AND (question LIKE %s \
    OR answer LIKE %s) \
    ORDER BY created_time DESC;"

    cur.execute(sql, [username, f'%{keyword}%', f'%{keyword}%'])
    history_res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)

    return history_res


# 置顶历史记录函数：使用historyId置顶，用户名貌似没啥用，保险起见，还是传了
def top_history_by_id(historyId, username):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        sql="UPDATE history \
        SET is_pinned = 1, pinned_time = NOW() \
        WHERE history_id = %s AND parent_id = 0 \
        AND is_deleted = 0 AND username = %s;"

        cur.execute(sql, [historyId, username])
        conn.commit()

        return 1
    except Exception as e:
        conn.rollback()
        print(f'置顶失败：{e}')
        return 0

    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 取消置顶历史记录函数
def cancel_top_history_by_id(historyId, username):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        sql="UPDATE history \
        SET is_pinned = 0, pinned_time = NULL \
        WHERE history_id = %s AND parent_id = 0 \
        AND is_deleted = 0 AND username = %s;"

        cur.execute(sql, [historyId, username])
        conn.commit()

        return 1
    except Exception as e:
        conn.rollback()
        print(f'取消置顶失败：{e}')
        return 0

    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 删除历史记录函数
def delete_history_by_id(historyId, username):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        sql="UPDATE history \
        SET is_deleted = 1 \
        WHERE username = %s AND is_deleted = 0 \
        AND ((history_id = %s AND parent_id = 0) OR parent_id = %s);"

        cur.execute(sql, [username, historyId, historyId])
        conn.commit()

        return 1
    except Exception as e:
        conn.rollback()
        print(f'删除失败：{e}')
        return 0

    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 保存当前对话记录函数
def save_current_conversation(question, answer, username, parentId, topic=None):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        # 没传主题，则表示是继续对话，不需要更新主题
        if topic is None:
            sql="INSERT INTO history (question, answer, username, parent_id) \
            VALUES (%s, %s, %s, %s);"

            cur.execute(sql, [question, answer, username, parentId])
            conn.commit()

            MySQLUtil.close_mysql_conn(cur, conn)
            return cur.lastrowid

        # 传了主题，则表示是新话题，需要增加主题
        else:
            sql="INSERT INTO history (question, answer, username, parent_id, topic) \
            VALUES (%s, %s, %s, %s, %s);"

            cur.execute(sql, [question, answer, username, parentId, topic])
            conn.commit()

            MySQLUtil.close_mysql_conn(cur, conn)
            return cur.lastrowid
    except Exception as e:
        conn.rollback()
        print(f'保存失败：{e}')
        return 0


# 重命名对话主题函数
def rename_conversation_topic(historyId, topic, username):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        sql="UPDATE history \
        SET topic = %s \
        WHERE history_id = %s AND username = %s \
        AND parent_id = 0 AND is_deleted = 0;"

        cur.execute(sql, [topic, historyId, username])
        conn.commit()
        return 1

    except Exception as e:
        conn.rollback()
        print(f'重命名失败：{e}')
        return 0
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 保存长期记忆函数
def save_long_memory(username, historyId, long_memory_summary, last_history_id):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    try:
        # 查询是否存在长期记忆：存在则update；不存在则insert
        sql="SELECT conversation_id FROM long_memory WHERE username = %s AND conversation_id = %s;"
        cur.execute(sql, [username, historyId])
        res=cur.fetchall()

        # 存在则update
        if len(res)>0:
            sql="UPDATE long_memory \
            SET summary = %s, last_history_id = %s, updated_time = NOW() \
            WHERE username = %s AND conversation_id = %s;"
            cur.execute(sql, [long_memory_summary, last_history_id, username, historyId])
        # 不存在则insert
        else:
            sql="INSERT INTO long_memory (username, conversation_id, summary, last_history_id, updated_time) \
            VALUES (%s, %s, %s, %s, NOW());"
            cur.execute(sql, [username, historyId, long_memory_summary, last_history_id])

        conn.commit()
        return 1

    except Exception as e:
        conn.rollback()
        print(f'保存失败：{e}')
        return 0
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)


# 获得已经总结的长期记忆内容函数
def get_long_memory(username, conversation_id):
    conn=MySQLUtil.get_mysql_conn()
    cur=conn.cursor()

    sql="SELECT summary, last_history_id, updated_time \
    FROM long_memory \
    WHERE username = %s AND conversation_id = %s \
    ORDER BY updated_time DESC LIMIT 1;"

    cur.execute(sql, [username, conversation_id])
    res=cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)

    return res


if __name__ == '__main__':
    # 查询左侧历史记录测试
    # print(get_menu_history_by_username('zz'))
    # 样子：[{'history_id': 1, 'question': '你好', 'created_time': datetime.datetime(...), 'is_pinned': 0, 'pinned_time': None},...]

    # 查询详细对话记录测试
    # print(get_detail_history_by_id(1))
    # 样子：[{'question': '你好', 'answer': '你好，我是个人AI助手'},...]

    # 置顶测试
    # flag=top_history_by_id(1, 'zz')
    # if flag == 0:
    #     print('置顶失败')
    # else:
    #     print('置顶成功')

    # 取消置顶测试
    # flag=cancel_top_history_by_id(1, 'zz')
    # if flag == 0:
    #     print('失败')
    # else:
    #     print('成功')

    # 逻辑删除测试
    # flag=delete_history_by_id(1, 'zz')
    # if flag == 0:
    #     print('失败')
    # else:
    #     print('成功')

    # 模糊查询测试
    # res=search_history_by_keyword('zz', '鹅')
    # print(res)
    # for item in res:
    #     print(item)

    # 重命名测试
    # flag=rename_conversation_topic(7, '第二次对话', 'zz')
    # if flag==0:
    #     print('失败')
    # else:
    #     print('成功')

    # 获得长期记忆测试
    res=get_long_memory('zz', 1)
    print(res)
    # 样子：[{'summary': 'test', 'last_history_id': 2, 'updated_time': datetime.datetime(2026, 8, 13, 19, 43, 21)}]