import db


def get_categories():
    sql = """SELECT id, group_name, name
             FROM categories
             ORDER BY id"""

    return db.query(sql)


def get_selected_categories(recipe_id):
    sql = """SELECT category_id
             FROM recipe_categories
             WHERE recipe_id = ?"""

    result = db.query(sql, (recipe_id,))

    return {row["category_id"] for row in result}


def validate_categories(type_ids, diet_ids):
    category_list = get_categories()

    valid_types = {
        str(category["id"])
        for category in category_list
        if category["group_name"] == "type"
    }

    valid_diets = {
        str(category["id"])
        for category in category_list
        if category["group_name"] == "diet"
    }

    if len(type_ids) != 1 or type_ids[0] not in valid_types:
        return False

    if any(diet_id not in valid_diets for diet_id in diet_ids):
        return False

    if len(diet_ids) != len(set(diet_ids)):
        return False

    return True