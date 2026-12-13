import db


def get_user_recipes(user_id):
    sql = """SELECT id, title
             FROM recipes
             WHERE user_id = ?
             ORDER BY id DESC"""

    return db.query(sql, (user_id,))