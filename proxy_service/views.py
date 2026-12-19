from flask import abort, redirect, render_template, request, session
from flask_login import current_user, login_required, login_user, logout_user

from auth import User
from menu import MENU
from settings import USER_API
from utils import ServiceUnavailable, call_api


@login_required
def index():
    return render_template(
        "logged.html", user=current_user, menu=MENU[current_user.role]
    )


# each user can only open the options of their own role
@login_required
def select_option(option):
    menu = MENU[current_user.role]
    if option not in menu:
        abort(403)

    return render_template(
        "option.html", user=current_user, menu=menu, title=menu[option]
    )


def login():
    if request.method == "GET":
        return render_template("login.html")

    name = request.form["name"].strip()
    password = request.form["password"]

    try:
        status, data = call_api(
            "POST", f"{USER_API}/login", {"name": name, "password": password}
        )
    except ServiceUnavailable:
        return render_template(
            "login.html", error="user service unavailable", name=name
        )

    if status != 200:
        error = data.get("error", "login failed")
        return render_template("login.html", error=error, name=name)

    login_user(User(data))

    return redirect("/")


def logout():
    try:
        logout_user()
    except ServiceUnavailable:
        session.clear()

    return redirect("/login")


def service_unavailable(error):
    return render_template("login.html", error="user service unavailable"), 503
