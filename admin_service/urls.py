import views


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    app.add_url_rule("/exams", view_func=views.list_exams)
    app.add_url_rule(
        "/exams/create", view_func=views.schedule_exam, methods=["GET", "POST"]
    )
    app.add_url_rule(
        "/exams/<int:exam_id>/enroll",
        view_func=views.enroll_exam,
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/exams/<int:exam_id>/print",
        view_func=views.order_printing,
        methods=["GET", "POST"],
    )

    app.add_url_rule("/exams/<int:exam_id>/pdf", view_func=views.download_exam_pdf)

    app.add_url_rule("/enrollments", view_func=views.list_enrollments)

    app.add_url_rule("/dashboard", view_func=views.dashboard)

    app.add_url_rule("/api/exams", view_func=views.get_exams)
    app.add_url_rule(
        "/api/exams/<int:exam_id>/students", view_func=views.get_exam_students
    )
    app.add_url_rule("/api/exams/<int:exam_id>/sheets", view_func=views.get_exam_sheets)
    app.add_url_rule(
        "/api/exams/<int:exam_id>/assigned-sheets",
        view_func=views.get_exam_assigned_sheets,
    )
    app.add_url_rule(
        "/api/students/<int:student_id>/exams", view_func=views.get_student_exams
    )
