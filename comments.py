import db


def get_comments(recipe_id):
    sql = """SELECT c.id, c.content, c.user_id,
                    u.username
             FROM comments c
             JOIN users u ON c.user_id = u.id
             WHERE c.recipe_id = ?
             ORDER BY c.id DESC"""

    return db.query(sql, (recipe_id,))


def add_comment(user_id, recipe_id, content):
    sql = """INSERT INTO comments (user_id, recipe_id, content)
             VALUES (?, ?, ?)"""

    return db.execute(sql, (user_id, recipe_id, content))



def get_user_comment_count(user_id):
    sql = """SELECT COUNT(*) AS comment_count
             FROM comments
             WHERE user_id = ?"""

    result = db.query(sql, (user_id,))

    return result[0]["comment_count"]