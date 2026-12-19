import views
from auth import role_required
from routes import ROUTES


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    app.add_url_rule("/options/<option>", view_func=views.select_option)

    app.add_url_rule("/login", view_func=views.login, methods=["GET", "POST"])
    app.add_url_rule("/logout", view_func=views.logout, methods=["POST"])

    for path, service, role in ROUTES:
        app.add_url_rule(
            path,
            endpoint=path,
            view_func=role_required(role)(views.forward_to(service)),
            methods=["GET", "POST", "DELETE"],
        )
