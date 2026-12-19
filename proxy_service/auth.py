from functools import wraps

from flask import abort, jsonify, redirect, request
from flask_login import LoginManager, UserMixin, current_user, login_required

from settings import USER_API
from utils import call_api

login_manager = LoginManager()


class User(UserMixin):
    def __init__(self, data):
        self.id = data["id"]
        self.name = data["name"]
        self.role = data["role"]


# the pages go to the login, but AJAX needs an error instead of the HTML of the login page
@login_manager.unauthorized_handler
def unauthorized():
    if request.path.startswith("/api/"):
        return jsonify(error="login required"), 401

    return redirect("/login")


@login_manager.user_loader
def load_user(user_id):
    status, data = call_api("GET", f"{USER_API}/users/{user_id}", user_id=user_id)
    if status != 200:
        return None

    return User(data)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)

            return view(*args, **kwargs)

        return wrapper

    return decorator
