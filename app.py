import os 
import sqlite3
import secrets

from flask import(
    Flask, render_template, request, 
    redirect, session, url_for, abort, flash
)
from werkzeug.security import generate_password_hash, check_password_hash


import users
import recipes
import comments
import categories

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

    if not expected_token or not token.isascii():
        abort(403)

    if not secrets.compare_digest(token, expected_token):
        abort(403)


def validate_recipe(title, ingredients, instructions,
                    type_ids, diet_ids):

    errors = []

    if not 1 <= len(title) <= 100:
        errors.append(
            "Reseptin nimen pituuden pitää olla 1-100 merkkiä"
        )

    if not 1 <= len(ingredients) <= 5000:
        errors.append(
            "Ainesten pituuden pitää olla 1-5000 merkkiä"
        )

    if not 1 <= len(instructions) <= 10000:
        errors.append(
            "Valmistusohjeen pituuden pitää olla 1-10000 merkkiä"
        )

    if not categories.validate_categories(type_ids, diet_ids):
        errors.append("Valitut luokittelut eivät kelpaa")

    return errors


@app.route("/")
def index():
    search = request.args.get("search", "").strip()

    recipe_list = recipes.get_recipes(search)

    return render_template(
        "index.html",
        recipes=recipe_list,
        search=search
    )

@app.route("/recipes/<int:recipe_id>")
def show_recipe(recipe_id):
    recipe = recipes.get_recipe(recipe_id)

    if recipe is None:
        abort(404)

    recipe_comments = comments.get_comments(recipe_id)

    return render_template(
        "recipe.html",
        recipe=recipe,
        comments=recipe_comments
    )


@app.route("/recipes/<int:recipe_id>/comments", methods=["POST"])
def add_comment(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    check_csrf()

    content = request.form.get("content", "").strip()

    if not 1 <= len(content) <= 1000:
        flash("Kommentin pituuden pitää olla 1-1000 merkkiä")
        return redirect(url_for("show_recipe", recipe_id=recipe_id))

    recipe = recipes.get_recipe(recipe_id)

    if recipe is None:
        abort(404)

    if recipe["user_id"] == session["user_id"]:
        abort(403)

    comments.add_comment(
        session["user_id"],
        recipe_id,
        content
    )

    return redirect(url_for("show_recipe", recipe_id=recipe_id))



@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)

    if user is None:
        abort(404)

    user_recipes = recipes.get_user_recipes(user_id)
    comment_count = comments.get_user_comment_count(user_id)

    return render_template(
        "user.html",
        user=user,
        recipes=user_recipes,
        recipe_count=len(user_recipes),
        comment_count=comment_count
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token

        return render_template("register.html", csrf_token = token, filled={})

    check_csrf()
    expected_token = session["csrf_token"]


    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    password_again = request.form.get("password_again", "")

    errors = []

    if not 3 <= len(username) <= 30:
        errors.append("Käyttäjätunnuksen pituuden pitää olla 3-30 merkkiä")
    
    if not 8 <= len(password) <= 128:
        errors.append("Salasanan pituuden pitää olla 8-128 merkkiä")

    if password != password_again:
        errors.append("Salasanat eivät täsmää")

    if errors: 
        for error in errors:
            flash(error)
        
        return render_template("register.html", csrf_token=expected_token, filled = {"username": username}), 400

    password_hash = generate_password_hash(password)

    try:
        users.create_user(username, password_hash)

    except sqlite3.IntegrityError:
        flash("Käyttäjätunnus on jo käytössä")

        return render_template(
            "register.html",
            csrf_token=expected_token,
            filled={"username": username}
        ), 400

    
    session.pop("csrf_token", None)
    flash("Tunnuksen luominen onnistui. Voit kirjautua sisään.")

    return redirect(url_for("index"))



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
        return render_template("login.html", csrf_token=token)

    check_csrf()

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    user = users.get_user_by_username(username)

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
    check_csrf()

    session.clear()
    return redirect(url_for("index"))




@app.route("/recipes/new", methods=["GET", "POST"])
def create_recipe():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "GET":
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)

        category_list = categories.get_categories()

        return render_template(
            "create_recipe.html",
            csrf_token=session["csrf_token"],
            categories=category_list,
            filled={},
            selected_categories=set()
        )

    check_csrf()

    title = request.form.get("title", "").strip()
    ingredients = request.form.get("ingredients", "").strip()
    instructions = request.form.get("instructions", "").strip()

    type_ids = request.form.getlist("type")
    diet_ids = request.form.getlist("diets")

    errors = validate_recipe(
        title,
        ingredients,
        instructions,
        type_ids,
        diet_ids
    )

    if errors:
        for error in errors:
            flash(error)

        filled = {
            "title": title,
            "ingredients": ingredients,
            "instructions": instructions
        }

        category_list = categories.get_categories()

        selected_categories = {
            category["id"]
            for category in category_list
            if str(category["id"]) in type_ids + diet_ids
        }

        return render_template(
            "create_recipe.html",
            csrf_token=session["csrf_token"],
            categories=category_list,
            filled=filled,
            selected_categories=selected_categories
        ), 400

    selected_ids = type_ids + diet_ids

    recipes.add_recipe(
        session["user_id"],
        title,
        ingredients,
        instructions,
        selected_ids
    )

    return redirect(url_for("index"))




@app.route("/recipes/<int:recipe_id>/edit", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    recipe = recipes.get_recipe(recipe_id)

    if recipe is None:
        abort(404)

    if recipe["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)

        category_list = categories.get_categories()

        selected_categories = categories.get_selected_categories(
            recipe_id
        )

        return render_template(
            "edit_recipe.html",
            recipe=recipe,
            csrf_token=session["csrf_token"],
            categories=category_list,
            selected_categories=selected_categories
        )

    check_csrf()

    title = request.form.get("title", "").strip()
    ingredients = request.form.get("ingredients", "").strip()
    instructions = request.form.get("instructions", "").strip()

    type_ids = request.form.getlist("type")
    diet_ids = request.form.getlist("diets")

    errors = validate_recipe(
        title,
        ingredients,
        instructions,
        type_ids,
        diet_ids
    )

    if errors:
        for error in errors:
            flash(error)

        filled = {
            "id": recipe_id,
            "user_id": recipe["user_id"],
            "title": title,
            "ingredients": ingredients,
            "instructions": instructions
        }

        category_list = categories.get_categories()

        selected_categories = {
            category["id"]
            for category in category_list
            if str(category["id"]) in type_ids + diet_ids
        }

        return render_template(
            "edit_recipe.html",
            recipe=filled,
            csrf_token=session["csrf_token"],
            categories=category_list,
            selected_categories=selected_categories
        ), 400

    selected_ids = type_ids + diet_ids

    updated = recipes.update_recipe(
        recipe_id,
        session["user_id"],
        title,
        ingredients,
        instructions,
        selected_ids
    )

    if not updated:
        abort(403)

    return redirect(url_for("index"))




@app.route("/recipes/<int:recipe_id>/delete", methods=["POST"])
def delete_recipe(recipe_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    check_csrf()

    recipe = recipes.get_recipe(recipe_id)

    if recipe is None:
        abort(404)

    if recipe["user_id"] != session["user_id"]:
        abort(403)

    deleted = recipes.delete_recipe(
        recipe_id,
        session["user_id"]
    )

    if not deleted:
        abort(403)

    return redirect(url_for("index"))
