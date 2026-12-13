import db


def get_comments(recipe_id):
    sql = """SELECT c.id, c.content, c.user_id,
                    u.username
             FROM comments c
             JOIN users u ON c.user_id = u.id
             WHERE c.recipe_id = ?
             ORDER BY c.id DESC"""

    return db.query(sql, (recipe_id,))