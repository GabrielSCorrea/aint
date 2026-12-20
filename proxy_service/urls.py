import views


def register_urls(app):
    app.add_url_rule("/", view_func=views.index)

    app.add_url_rule("/login", view_func=views.login, methods=["GET", "POST"])
    app.add_url_rule("/logout", view_func=views.logout, methods=["POST"])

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
    app.add_url_rule("/dashboard", view_func=views.dashboard)

    app.add_url_rule("/assignments", view_func=views.list_assignments)
    app.add_url_rule(
        "/assignments/create", view_func=views.assign_professor, methods=["GET", "POST"]
    )

    app.add_url_rule("/scans", view_func=views.list_scans)
    app.add_url_rule(
        "/scans/upload", view_func=views.upload_scan, methods=["GET", "POST"]
    )
    app.add_url_rule("/scans/<int:exam_pdf_id>/pdf", view_func=views.download_scan)
    app.add_url_rule(
        "/scans/<int:exam_pdf_id>/remove", view_func=views.remove_scan, methods=["POST"]
    )

    app.add_url_rule("/corrections", view_func=views.list_pending)
    app.add_url_rule("/corrections/done", view_func=views.list_corrected)
    app.add_url_rule(
        "/corrections/<int:correction_id>",
        view_func=views.correct_answer,
        methods=["GET", "POST"],
    )
    app.add_url_rule(
        "/corrections/<int:correction_id>/image", view_func=views.correction_image
    )

    app.add_url_rule("/enrollments", view_func=views.list_enrollments)
    app.add_url_rule("/grades", view_func=views.list_grades)
    app.add_url_rule("/resolutions", view_func=views.list_resolutions)
    app.add_url_rule("/resolutions/<int:sheet_id>", view_func=views.show_resolution)
    app.add_url_rule("/resolutions/<int:sheet_id>/pdf", view_func=views.resolution_pdf)
    app.add_url_rule(
        "/resolutions/<int:sheet_id>/<int:question_number>/image",
        view_func=views.resolution_image,
    )

    app.add_url_rule("/attendances", view_func=views.attendances_page)
    # used by the page above with AJAX
    app.add_url_rule("/api/qr-codes", view_func=views.read_qr_code, methods=["POST"])
    app.add_url_rule("/api/exams/<int:exam_id>/students", view_func=views.get_students)
    app.add_url_rule(
        "/api/attendances", view_func=views.create_attendance, methods=["POST"]
    )
    app.add_url_rule(
        "/api/attendances/<int:exam_id>/<int:student_id>",
        view_func=views.delete_attendance,
        methods=["DELETE"],
    )
