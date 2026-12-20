import views


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    # the single page, everything else is done with the REST endpoints
    app.add_url_rule("/attendances", view_func=views.attendances_page)

    app.add_url_rule("/api/qr-codes", view_func=views.read_qr_code, methods=["POST"])
    app.add_url_rule("/api/exams/<int:exam_id>/students", view_func=views.get_students)
    # used by the admin service
    app.add_url_rule(
        "/api/students/<int:student_id>/sheets", view_func=views.get_student_sheets
    )
    app.add_url_rule("/api/attendances", view_func=views.get_attendances)
    app.add_url_rule(
        "/api/attendances", view_func=views.create_attendance, methods=["POST"]
    )
    app.add_url_rule(
        "/api/attendances/<int:exam_id>/<int:student_id>",
        view_func=views.delete_attendance,
        methods=["DELETE"],
    )
