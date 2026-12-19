import views


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    app.add_url_rule("/grades", view_func=views.list_grades)

    app.add_url_rule("/api/sheets", view_func=views.get_sheets)
    app.add_url_rule(
        "/api/grades/<int:sheet_id>/<int:question_number>",
        view_func=views.save_grade,
        methods=["PUT"],
    )
