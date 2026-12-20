import views


def register_urls(app):
    app.add_url_rule("/api/logs", view_func=views.create_log, methods=["POST"])
