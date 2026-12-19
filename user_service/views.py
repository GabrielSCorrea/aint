from flask import jsonify, redirect, render_template, request
from flask_login import login_required, login_user, logout_user

import models
import utils


def login():
    if request.method == "GET":
        return render_template("login.html")

    name = request.form["name"].strip()
    password = request.form["password"]

    user = models.User.authenticate(name, password)

    if not user:
        error = "invalid name or password"
    elif not user.is_superuser:
        error = "only super users can log in here"
    else:
        login_user(user)

        return redirect("/users")

    return render_template("login.html", error=error, name=name)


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
        name = request.form["name"].strip()
        password = request.form["password"]
        role = request.form["role"]

        error = models.User.validate(name, password, role)

        if error:
            return render_template(
                "add_user.html", roles=models.ROLES, error=error, name=name, role=role
            )

        models.User.create(name, password, role)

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

        if errors:
            return render_template(
                "bulk_add_users.html",
                roles=models.ROLES,
                users_text=text,
                errors=errors,
            )

        models.User.bulk_create(users)

        return redirect("/users")


def user_json(user):
    return {"id": user.id, "name": user.name, "role": user.role_name}


def api_login():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    password = str(data.get("password", ""))

    if not name or not password:
        return jsonify(error="name and password are required"), 400

    user = models.User.authenticate(name, password)

    # super users only log in here, so for the other services they do not exist
    if not user or user.is_superuser:
        return jsonify(error="invalid name or password"), 401

    return jsonify(user_json(user))


# GET /api/users?role=student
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
