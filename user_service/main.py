from flask import Flask

from auth import login_manager
from models import User, bcrypt
from settings import (
    SECRET_KEY,
    SESSION_COOKIE_NAME,
    SUPERUSER_NAME,
    SUPERUSER_PASSWORD,
    session,
)
from urls import register_urls

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_COOKIE_NAME"] = SESSION_COOKIE_NAME
bcrypt.init_app(app)
login_manager.init_app(app)
register_urls(app)


@app.teardown_appcontext
def remove_session(exception=None):
    session.remove()


User.ensure_superuser(SUPERUSER_NAME, SUPERUSER_PASSWORD)
session.remove()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
