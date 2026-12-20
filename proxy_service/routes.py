from settings import (
    ADMIN_SERVICE,
    CORRECTION_SERVICE,
    GRADES_SERVICE,
    PRESENCE_SERVICE,
)

# the requests forwarded by the proxy: path, service that answers it and role that can use it
# the paths are the same in the proxy and in the service, so the links of the pages work in both
ROUTES = [
    ("/exams", ADMIN_SERVICE, "administrator"),
    ("/exams/create", ADMIN_SERVICE, "administrator"),
    ("/exams/<int:exam_id>/enroll", ADMIN_SERVICE, "administrator"),
    ("/exams/<int:exam_id>/print", ADMIN_SERVICE, "administrator"),
    ("/exams/<int:exam_id>/pdf", ADMIN_SERVICE, "administrator"),
    ("/dashboard", ADMIN_SERVICE, "administrator"),
    ("/assignments", CORRECTION_SERVICE, "administrator"),
    ("/assignments/create", CORRECTION_SERVICE, "administrator"),
    ("/scans", CORRECTION_SERVICE, "administrator"),
    ("/scans/upload", CORRECTION_SERVICE, "administrator"),
    ("/scans/<int:exam_pdf_id>/pdf", CORRECTION_SERVICE, "administrator"),
    ("/scans/<int:exam_pdf_id>/remove", CORRECTION_SERVICE, "administrator"),
    ("/corrections", CORRECTION_SERVICE, "professor"),
    ("/corrections/done", CORRECTION_SERVICE, "professor"),
    ("/corrections/<int:correction_id>", CORRECTION_SERVICE, "professor"),
    ("/corrections/<int:correction_id>/image", CORRECTION_SERVICE, "professor"),
    ("/enrollments", ADMIN_SERVICE, "student"),
    ("/grades", GRADES_SERVICE, "student"),
    ("/resolutions", CORRECTION_SERVICE, "student"),
    ("/resolutions/<int:sheet_id>", CORRECTION_SERVICE, "student"),
    ("/resolutions/<int:sheet_id>/pdf", CORRECTION_SERVICE, "student"),
    (
        "/resolutions/<int:sheet_id>/<int:question_number>/image",
        CORRECTION_SERVICE,
        "student",
    ),
    ("/attendances", PRESENCE_SERVICE, "invigilator"),
    # used by the page above with AJAX
    ("/api/qr-codes", PRESENCE_SERVICE, "invigilator"),
    ("/api/exams/<int:exam_id>/students", PRESENCE_SERVICE, "invigilator"),
    ("/api/attendances", PRESENCE_SERVICE, "invigilator"),
    (
        "/api/attendances/<int:exam_id>/<int:student_id>",
        PRESENCE_SERVICE,
        "invigilator",
    ),
]

# the pages that show names: role of the users that the proxy gets from the user service
# and field of the form with their ids, that are verified before forwarding the request
PAGES_WITH_USERS = {
    "/exams/<int:exam_id>/enroll": ("student", "student_ids"),
    "/assignments": ("professor", None),
    "/assignments/create": ("professor", "professor_id"),
    "/attendances": ("student", None),
}

# the pages that show the name of exams, that the proxy gets from the admin service
PAGES_WITH_EXAMS = [
    "/corrections",
    "/corrections/done",
    "/corrections/<int:correction_id>",
]
