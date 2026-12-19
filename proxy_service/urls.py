import views
from auth import role_required
from routes import PAGES_WITH_EXAMS, PAGES_WITH_USERS, ROUTES


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    app.add_url_rule("/login", view_func=views.login, methods=["GET", "POST"])
    app.add_url_rule("/logout", view_func=views.logout, methods=["POST"])

    for path, service, role in ROUTES:
        users_role, users_field = PAGES_WITH_USERS.get(path, (None, None))
        view = views.forward_to(
            service, users_role, users_field, show_exams=path in PAGES_WITH_EXAMS
        )

        app.add_url_rule(
            path,
            endpoint=path,
            view_func=role_required(role)(view),
            methods=["GET", "POST", "DELETE"],
        )
