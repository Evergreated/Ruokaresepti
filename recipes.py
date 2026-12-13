import db


def get_user_recipes(user_id):
    sql = """SELECT id, title
             FROM recipes
             WHERE user_id = ?
             ORDER BY id DESC"""

    return db.query(sql, (user_id,))


def get_recipes(search=""):
    sql = """SELECT r.id, r.user_id, r.title,
                    r.ingredients, r.instructions,
                    GROUP_CONCAT(c.name, ', ') AS categories
             FROM recipes r
             LEFT JOIN recipe_categories rc
                 ON r.id = rc.recipe_id
             LEFT JOIN categories c
                 ON rc.category_id = c.id"""

    params = ()

    if search:
        sql += " WHERE r.title LIKE ?"
        params = ("%" + search + "%",)

    sql += " GROUP BY r.id ORDER BY r.id DESC"

    return db.query(sql, params)


def get_recipe(recipe_id):
    sql = """SELECT id, user_id, title,
                    ingredients, instructions
             FROM recipes
             WHERE id = ?"""

    result = db.query(sql, (recipe_id,))
    return result[0] if result else None