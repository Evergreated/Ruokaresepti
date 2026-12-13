import os 
import sqlite3
import secrets

from flask import(
    Flask, render_template, request, 
    redirect, session, url_for, abort, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

import db


app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

@app.context_processor
def inject_auth():
    if "user_id" in session:
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)

    return {"csrf_token": session.get("csrf_token")}


def check_csrf():
    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        abort(403)


@app.route("/")
def index():
    search = request.args.get("search", "").strip()

    connection = db.get_connection()

    try:
        if search:
            recipes = connection.execute(
                """SELECT r.id, r.user_id, r.title,
                          r.ingredients, r.instructions,
                          GROUP_CONCAT(c.name, ', ') AS categories
                   FROM recipes r
                   LEFT JOIN recipe_categories rc
                       ON r.id = rc.recipe_id
                   LEFT JOIN categories c
                       ON rc.category_id = c.id
                   WHERE r.title LIKE ?
                   GROUP BY r.id
                   ORDER BY r.id DESC""",
                ("%" + search + "%",)
            ).fetchall()
        else:
            recipes = connection.execute(
                """SELECT r.id, r.user_id, r.title,
                          r.ingredients, r.instructions,
                          GROUP_CONCAT(c.name, ', ') AS categories
                   FROM recipes r
                   LEFT JOIN recipe_categories rc
                       ON r.id = rc.recipe_id
                   LEFT JOIN categories c
                       ON rc.category_id = c.id
                   GROUP BY r.id
                   ORDER BY r.id DESC"""
            ).fetchall()
    finally:
        connection.close()

    return render_template(
        "index.html",
        recipes=recipes,
        search=search
    )


@app.route("/recipes/<int:recipe_id>")
def show_recipe(recipe_id):
    connection = db.get_connection()

    try:
        recipe = connection.execute(
            """SELECT id, user_id, title,
                      ingredients, instructions
               FROM recipes
               WHERE id = ?""",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            abort(404)

        comments = connection.execute(
            """SELECT c.id, c.content, c.user_id,
                      u.username
               FROM comments c
               JOIN users u ON c.user_id = u.id
               WHERE c.recipe_id = ?
               ORDER BY c.id DESC""",
            (recipe_id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "recipe.html",
        recipe=recipe,
        comments=comments
    )



@app.route("/recipes/<int:recipe_id>/comments", methods=["POST"])
def add_comment(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        abort(403)

    content = request.form.get("content", "").strip()

    if not content or len(content) > 1000:
        abort(400)

    connection = db.get_connection()

    try:
        recipe = connection.execute(
            "SELECT user_id FROM recipes WHERE id = ?",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            abort(404)

        if recipe["user_id"] == session["user_id"]:
            abort(403)

        connection.execute(
            """INSERT INTO comments (user_id, recipe_id, content)
               VALUES (?, ?, ?)""",
            (session["user_id"], recipe_id, content)
        )

        connection.commit()

    finally:
        connection.close()

    return redirect(url_for("show_recipe", recipe_id=recipe_id))



@app.route("/user/<int:user_id>")
def show_user(user_id):
    connection = db.get_connection()

    try:
        user = connection.execute(
            "SELECT id, username FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            abort(404)

        recipes = connection.execute(
            """SELECT id, title
               FROM recipes
               WHERE user_id = ?
               ORDER BY id DESC""",
            (user_id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "user.html",
        user=user,
        recipes=recipes,
        recipe_count=len(recipes)
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token

        return render_template("register.html", csrf_token = token, filled={})

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token","")

    if not expected_token or not secrets.compare_digest(token, expected_token):
        abort(403)


    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    errors = []

    if not 3 <= len(username) <= 30:
        errors.append("Käyttäjätunnuksen pituuden pitää olla 3-30 merkkiä")
    
    if not 8 <= len(password) <= 128:
        errors.append("Salasanan pituuden pitää olla 8-128 merkkiä")

    if errors: 
        for error in errors:
            flash(error)
        
        return render_template("register.html", csrf_token=expected_token, filled = {"username": username}), 400

    password_hash = generate_password_hash(password)

    connection = db.get_connection()

    try: 
        connection.execute(
            """INSERT INTO users (username, password_hash)
               values (?, ?)""", 
               (username, password_hash)
        )
        connection.commit()

    except sqlite3.IntegrityError:
        flash("Käyttäjätunnus on jo käytössä") 

        return render_template("register.html", csrf_token=expected_token, filled={"username": username}), 400
    finally:
        connection.close()
    
    session.pop("csrf_token", None)
    flash("Tunnuksen luomimen onnistui. Voit kirjautua sisään.")

    return redirect(url_for("index"))



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
        return render_template("login.html", csrf_token=token)

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        return "Virheellinen lomakepyyntö", 403

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    connection = db.get_connection()
    user = connection.execute(
        "SELECT id, password_hash FROM users WHERE username = ?",
        (username,)
    ).fetchone()
    connection.close()

    if user is None or not check_password_hash(
        user["password_hash"], password
    ):
        flash("Virheellinen käyttäjätunnus tai salasana")
        return render_template(
            "login.html",
            csrf_token=session["csrf_token"]
        )
    session.clear()
    session["user_id"] = user["id"]

    return redirect(url_for("index"))



@app.route("/logout", methods=["POST"])
def logout():
    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        return "Virheellinen lomakepyyntö", 403

    session.clear()
    return redirect(url_for("index"))




@app.route("/recipes/new", methods=["GET", "POST"])
def create_recipe():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)

        connection = db.get_connection()

        try:
            categories = connection.execute(
                """SELECT id, group_name, name
                   FROM categories
                   ORDER BY id"""
            ).fetchall()
        finally:
            connection.close()

        return render_template(
            "create_recipe.html",
            csrf_token=session["csrf_token"],
            categories=categories
        )

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token, expected_token
    ):
        abort(403)

    title = request.form.get("title", "").strip()
    ingredients = request.form.get("ingredients", "").strip()
    instructions = request.form.get("instructions", "").strip()

    type_id = request.form.get("type", "")
    diet_ids = request.form.getlist("diets")

    if not title or len(title) > 100:
        return "Reseptin nimi ei kelpaa", 400

    if not ingredients or len(ingredients) > 5000:
        return "Ainekset eivät kelpaa", 400

    if not instructions or len(instructions) > 10000:
        return "Valmistusohje ei kelpaa", 400

    connection = db.get_connection()

    try:
        categories = connection.execute(
            "SELECT id, group_name FROM categories"
        ).fetchall()

        valid_types = {
            str(category["id"])
            for category in categories
            if category["group_name"] == "type"
        }

        valid_diets = {
            str(category["id"])
            for category in categories
            if category["group_name"] == "diet"
        }

        if type_id not in valid_types:
            abort(400)

        if (
            any(diet_id not in valid_diets for diet_id in diet_ids)
            or len(diet_ids) != len(set(diet_ids))
        ):
            abort(400)

        cursor = connection.execute(
            """INSERT INTO recipes
               (user_id, title, ingredients, instructions)
               VALUES (?, ?, ?, ?)""",
            (
                session["user_id"],
                title,
                ingredients,
                instructions
            )
        )

        recipe_id = cursor.lastrowid

        connection.execute(
            """INSERT INTO recipe_categories
               (recipe_id, category_id)
               VALUES (?, ?)""",
            (recipe_id, int(type_id))
        )

        for diet_id in diet_ids:
            connection.execute(
                """INSERT INTO recipe_categories
                   (recipe_id, category_id)
                   VALUES (?, ?)""",
                (recipe_id, int(diet_id))
            )

        connection.commit()

    finally:
        connection.close()

    return redirect(url_for("index"))




@app.route("/recipes/<int:recipe_id>/edit", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = db.get_connection()

    try:
        recipe = connection.execute(
            """SELECT id, user_id, title, ingredients, instructions
               FROM recipes WHERE id = ?""",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            abort(404)

        if recipe["user_id"] != session["user_id"]:
            abort(403)

        if request.method == "GET":
            if "csrf_token" not in session:
                session["csrf_token"] = secrets.token_urlsafe(32)
            
            categories = connection.execute(
                """ SELECT id, group_name, name FROM categories ORDER BY id"""
            ).fetchall()

            selected_rows = connection.execute(
                """SELECT category_id FROM recipe_categories WHERE recipe_id = ?""", 
                (recipe_id,)
            ).fetchall()

            selected_categories = {
                row["category_id"] for row in selected_rows
            }

            return render_template(
                "edit_recipe.html",
                recipe=recipe,
                csrf_token=session["csrf_token"],
                categories = categories,
                selected_categories = selected_categories
            )

        token = request.form.get("csrf_token", "")
        expected_token = session.get("csrf_token", "")

        if not expected_token or not secrets.compare_digest(
            token, expected_token
        ):
            abort(403)


        title = request.form.get("title", "").strip()
        ingredients = request.form.get("ingredients", "").strip()
        instructions = request.form.get("instructions", "").strip()

        type_ids = request.form.getlist("type")
        diet_ids = request.form.getlist("diets")

        if not title or len(title) > 100:
            return "Reseptin nimi ei kelpaa", 400

        if not ingredients or len(ingredients) > 5000:
            return "Ainekset eivät kelpaa", 400

        if not instructions or len(instructions) > 10000:
            return "Valmistusohje ei kelpaa", 400

        categories = connection.execute(
            "SELECT id, group_name FROM categories"
        ).fetchall()

        valid_types = {
            str(category["id"])
            for category in categories
            if category["group_name"] == "type"
        }

        valid_diets = {
            str(category["id"])
            for category in categories
            if category["group_name"] == "diet"
        }

        if len(type_ids) != 1 or type_ids[0] not in valid_types:
            abort(400)

        if (
            any(diet_id not in valid_diets for diet_id in diet_ids)
            or len(diet_ids) != len(set(diet_ids))
        ):
            abort(400)

        connection.execute(
            """UPDATE recipes
               SET title = ?, ingredients = ?, instructions = ?
               WHERE id = ? AND user_id = ?""",
            (
                title,
                ingredients,
                instructions,
                recipe_id,
                session["user_id"]
            )
        )

        connection.execute(
            "DELETE FROM recipe_categories WHERE recipe_id = ?",
            (recipe_id,)
        )

        selected_ids = [type_ids[0]] + diet_ids

        for category_id in selected_ids:
            connection.execute(
                """INSERT INTO recipe_categories
                   (recipe_id, category_id)
                   VALUES (?, ?)""",
                (recipe_id, int(category_id))
            )

        connection.commit()


    finally:
        connection.close()

    return redirect(url_for("index"))




@app.route("/recipes/<int:recipe_id>/delete", methods=["POST"])
def delete_recipe(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    check_csrf()

    connection = db.get_connection()

    try:
        recipe = connection.execute(
            "SELECT user_id FROM recipes WHERE id = ?",
            (recipe_id,)
        ).fetchone()

        if recipe is None:
            abort(404)

        if recipe["user_id"] != session["user_id"]:
            abort(403)


        connection.execute(
            "DELETE FROM comments WHERE recipe_id = ?",
             (recipe_id,)
        )    

        connection.execute(
            "DELETE FROM recipe_categories WHERE recipe_id = ?",
            (recipe_id,)
        )
        connection.execute("DELETE FROM recipes WHERE id = ? AND user_id = ?", (recipe_id, session["user_id"]))
        connection.commit()

    finally:
        connection.close()

    return redirect(url_for("index"))
