from flask import abort, redirect, render_template, request, session
from flask_login import current_user, login_required, login_user, logout_user

from auth import User
from menu import MENU
from settings import USER_API
from utils import ServiceUnavailable, call_api, forward_request

FORWARDED_HEADERS = ["Content-Type", "Content-Disposition", "Location"]


@login_required
def index():
    return render_template(
        "logged.html", user=current_user, menu=MENU[current_user.role]
    )


# each user can only open the options of their own role
@login_required
def select_option(option):
    menu = MENU[current_user.role]
    for title, path in menu.items():
        if path == request.path:
            return render_template(
                "option.html", user=current_user, menu=menu, title=title
            )

    abort(403)


def forward_to(service):
    def view(**path_values):
        return forward(service)

    return view


def forward(service):
    menu = MENU[current_user.role]

    try:
        response = forward_request(service, request, current_user)
    except ServiceUnavailable:
        page = render_template("unavailable.html", user=current_user, menu=menu)
        return page, 503

    headers = {}
    for name in FORWARDED_HEADERS:
        if name in response.headers:
            headers[name] = response.headers[name]

    # the pages keep their content, but with the menu of the proxy
    body = response.content
    if headers.get("Content-Type", "").startswith("text/html"):
        _, main, rest = response.text.partition("<main>")
        if main:
            content, _, _ = rest.rpartition("</main>")
            body = render_template(
                "service_page.html", user=current_user, menu=menu, content=content
            )

    return body, response.status_code, headers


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
