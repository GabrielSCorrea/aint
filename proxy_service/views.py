from flask import redirect, render_template, request, session
from flask_login import current_user, login_required, login_user, logout_user

from auth import User
from menu import MENU
from settings import ADMIN_API, USER_API
from utils import ServiceUnavailable, call_api, forward_request

FORWARDED_HEADERS = ["Content-Type", "Content-Disposition", "Location"]


@login_required
def index():
    return render_template(
        "logged.html", user=current_user, menu=MENU[current_user.role]
    )


def forward_to(service, users_role=None, users_field=None, show_exams=False):
    def view(**path_values):
        return forward(service, users_role, users_field, show_exams)

    return view


def forward(service, users_role, users_field, show_exams):
    menu = MENU[current_user.role]
    # read first, as it is not available after reading the form
    request.get_data()

    users = None
    if users_role:
        users = get_users(users_role)

        unknown_id = find_unknown_id(users, users_field)
        if unknown_id:
            page = render_template(
                "invalid_user.html",
                user=current_user,
                menu=menu,
                role=users_role,
                user_id=unknown_id,
            )
            return page, 400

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
                "service_page.html",
                user=current_user,
                menu=menu,
                content=content,
                users=users,
                exams=get_exams() if show_exams else [],
            )

    return body, response.status_code, headers


def get_users(role):
    status, users = call_api(
        "GET", f"{USER_API}/users?role={role}", user_id=current_user.id
    )
    if status != 200:
        raise ServiceUnavailable()

    return users


# without the admin service the pages still work, but show the ids
def get_exams():
    try:
        status, exams = call_api("GET", f"{ADMIN_API}/exams", user_id=current_user.id)
    except ServiceUnavailable:
        return []

    return exams if status == 200 else []


# returns the first id of the form that is not from one of the users
def find_unknown_id(users, field):
    if field is None:
        return None

    ids = []
    for user in users:
        ids.append(str(user["id"]))

    for user_id in request.form.getlist(field):
        # an empty field is verified by the service
        if user_id and user_id not in ids:
            return user_id

    return None


def login():
    if request.method == "GET":
        return render_template("login.html")

    number = request.form["number"].strip()
    password = request.form["password"]

    try:
        status, data = call_api(
            "POST", f"{USER_API}/login", {"number": number, "password": password}
        )
    except ServiceUnavailable:
        return render_template(
            "login.html", error="user service unavailable", number=number
        )

    if status != 200:
        error = data.get("error", "login failed")
        return render_template("login.html", error=error, number=number)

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
