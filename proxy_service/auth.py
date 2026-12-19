from functools import wraps

from flask import abort
from flask_login import LoginManager, UserMixin, current_user, login_required

from settings import USER_API
from utils import call_api

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = None


class User(UserMixin):
    def __init__(self, data):
        self.id = data["id"]
        self.name = data["name"]
        self.role = data["role"]


@login_manager.user_loader
def load_user(user_id):
    status, data = call_api("GET", f"{USER_API}/users/{user_id}")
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
