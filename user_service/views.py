from flask import jsonify, redirect, render_template, request
from flask_login import login_required, login_user, logout_user

import models
import utils


def login():
    if request.method == "GET":
        return render_template("login.html")

    number = request.form["number"].strip()
    password = request.form["password"]

    user = models.User.authenticate(number, password)

    if not user:
        error = "invalid card number or password"
    elif not user.is_superuser:
        error = "only super users can log in here"
    else:
        login_user(user)

        return redirect("/users")

    return render_template("login.html", error=error, number=number)


def logout():
    logout_user()

    return redirect("/login")


@login_required
def index():
    return redirect("/users")


@login_required
def list_users():
    return render_template("list_users.html", users=models.User.all())


@login_required
def add_user():
    if request.method == "GET":
        return render_template("add_user.html", roles=models.ROLES)
    else:
        number = request.form["number"].strip()
        name = request.form["name"].strip()
        password = request.form["password"]
        role = request.form["role"]

        error = models.User.validate(number, name, password, role)

        if error is None and not models.User.create(number, name, password, role):
            error = f"card number '{number}' is already in use"

        if error:
            return render_template(
                "add_user.html",
                roles=models.ROLES,
                error=error,
                number=number,
                name=name,
                role=role,
            )

        return redirect("/users")


@login_required
def bulk_add_users():
    if request.method == "GET":
        return render_template("bulk_add_users.html", roles=models.ROLES)
    else:
        text = request.form["users_text"]
        users, errors = utils.parse_users_text(text)

        if not users and not errors:
            errors = ["no users given"]

        if not errors and not models.User.bulk_create(users):
            errors = ["some of the card numbers are already in use"]

        if errors:
            return render_template(
                "bulk_add_users.html",
                roles=models.ROLES,
                users_text=text,
                errors=errors,
            )

        return redirect("/users")


def user_json(user):
    return {
        "id": user.id,
        "number": user.number,
        "name": user.name,
        "role": user.role_name,
    }


def api_login():
    data = request.get_json(silent=True) or {}
    number = str(data.get("number", "")).strip()
    password = str(data.get("password", ""))

    if not number or not password:
        return jsonify(error="card number and password are required"), 400

    user = models.User.authenticate(number, password)

    if not user or user.is_superuser:
        return jsonify(error="invalid card number or password"), 401

    return jsonify(user_json(user))


def get_users():
    role = request.args.get("role")

    if role not in models.ROLES:
        return jsonify(error=f"role must be one of: {', '.join(models.ROLES)}"), 400

    users = []
    for user in models.User.with_role(role):
        users.append(user_json(user))

    return jsonify(users)


def get_user(user_id):
    user = models.User.get(user_id)

    if not user:
        return jsonify(error="user not found"), 404

    return jsonify(user_json(user))
