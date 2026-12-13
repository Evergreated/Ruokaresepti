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
                    u.username,
                    GROUP_CONCAT(c.name, ', ') AS categories
             FROM recipes r
             JOIN users u ON r.user_id = u.id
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



def add_recipe(user_id, title, ingredients, instructions, category_ids):
    connection = db.get_connection()

    try:
        cursor = connection.execute(
            """INSERT INTO recipes
               (user_id, title, ingredients, instructions)
               VALUES (?, ?, ?, ?)""",
            (user_id, title, ingredients, instructions)
        )

        recipe_id = cursor.lastrowid

        for category_id in category_ids:
            connection.execute(
                """INSERT INTO recipe_categories
                   (recipe_id, category_id)
                   VALUES (?, ?)""",
                (recipe_id, int(category_id))
            )

        connection.commit()

        return recipe_id

    finally:
        connection.close()



def update_recipe(recipe_id, user_id, title, ingredients,
                  instructions, category_ids):

    connection = db.get_connection()

    try:
        cursor = connection.execute(
            """UPDATE recipes
               SET title = ?, ingredients = ?, instructions = ?
               WHERE id = ? AND user_id = ?""",
            (title, ingredients, instructions, recipe_id, user_id)
        )

        if cursor.rowcount != 1:
            connection.rollback()
            return False

        connection.execute(
            """DELETE FROM recipe_categories
               WHERE recipe_id = ?""",
            (recipe_id,)
        )

        for category_id in category_ids:
            connection.execute(
                """INSERT INTO recipe_categories
                   (recipe_id, category_id)
                   VALUES (?, ?)""",
                (recipe_id, int(category_id))
            )

        connection.commit()

        return True

    finally:
        connection.close()


def delete_recipe(recipe_id, user_id):
    connection = db.get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        recipe = connection.execute(
            """SELECT id FROM recipes
               WHERE id = ? AND user_id = ?""",
            (recipe_id, user_id)
        ).fetchone()

        if recipe is None:
            connection.rollback()
            return False

        connection.execute(
            "DELETE FROM comments WHERE recipe_id = ?",
            (recipe_id,)
        )

        connection.execute(
            "DELETE FROM recipe_categories WHERE recipe_id = ?",
            (recipe_id,)
        )

        connection.execute(
            "DELETE FROM recipes WHERE id = ? AND user_id = ?",
            (recipe_id, user_id)
        )

        connection.commit()

        return True

    finally:
        connection.close()