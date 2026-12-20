from flask import redirect, render_template, request, session
from flask_login import current_user, login_required, login_user, logout_user

from auth import User, role_required
from settings import (
    ADMIN_API,
    ADMIN_SERVICE,
    CORRECTION_SERVICE,
    GRADES_SERVICE,
    PRESENCE_SERVICE,
    USER_API,
)
from utils import ServiceUnavailable, call_api, forward_request

FORWARDED_HEADERS = ["Content-Type", "Content-Disposition", "Location"]


@login_required
def index():
    return render_template("logged.html", user=current_user)


def forward(service, users_role=None, users_field=None, show_exams=False):
    request.get_data()

    users = None
    if users_role:
        users = get_users(users_role)

        unknown_id = find_unknown_id(users, users_field)
        if unknown_id:
            page = render_template(
                "invalid_user.html",
                user=current_user,
                role=users_role,
                user_id=unknown_id,
            )
            return page, 400

    try:
        response = forward_request(service, request, current_user)
    except ServiceUnavailable:
        page = render_template("unavailable.html", user=current_user)
        return page, 503

    headers = {}
    for name in FORWARDED_HEADERS:
        if name in response.headers:
            headers[name] = response.headers[name]

    body = response.content
    if headers.get("Content-Type", "").startswith("text/html"):
        _, main, rest = response.text.partition("<main>")
        if main:
            content, _, _ = rest.rpartition("</main>")
            body = render_template(
                "service_page.html",
                user=current_user,
                content=content,
                users=users,
                exams=get_exams() if show_exams else [],
            )

    return body, response.status_code, headers


def get_users(role):
    status, users = call_api(
        "GET", f"{USER_API}/users?role={role}", user_id=current_user.id
    )
    if status != 200:
        raise ServiceUnavailable()

    return users


def get_exams():
    try:
        status, exams = call_api("GET", f"{ADMIN_API}/exams", user_id=current_user.id)
    except ServiceUnavailable:
        return []

    return exams if status == 200 else []


def find_unknown_id(users, field):
    if field is None:
        return None

    ids = []
    for user in users:
        ids.append(str(user["id"]))

    for user_id in request.form.getlist(field):
        if user_id and user_id not in ids:
            return user_id

    return None


@role_required("administrator")
def list_exams():
    return forward(ADMIN_SERVICE)


@role_required("administrator")
def schedule_exam():
    return forward(ADMIN_SERVICE)


@role_required("administrator")
def enroll_exam(exam_id):
    return forward(ADMIN_SERVICE, users_role="student", users_field="student_ids")


@role_required("administrator")
def order_printing(exam_id):
    return forward(ADMIN_SERVICE)


@role_required("administrator")
def download_exam_pdf(exam_id):
    return forward(ADMIN_SERVICE)


@role_required("administrator")
def dashboard():
    return forward(ADMIN_SERVICE)


@role_required("administrator")
def list_assignments():
    return forward(CORRECTION_SERVICE, users_role="professor")


@role_required("administrator")
def assign_professor():
    return forward(
        CORRECTION_SERVICE, users_role="professor", users_field="professor_id"
    )


@role_required("administrator")
def list_scans():
    return forward(CORRECTION_SERVICE)


@role_required("administrator")
def upload_scan():
    return forward(CORRECTION_SERVICE)


@role_required("administrator")
def download_scan(exam_pdf_id):
    return forward(CORRECTION_SERVICE)


@role_required("administrator")
def remove_scan(exam_pdf_id):
    return forward(CORRECTION_SERVICE)


@role_required("professor")
def list_pending():
    return forward(CORRECTION_SERVICE, show_exams=True)


@role_required("professor")
def list_corrected():
    return forward(CORRECTION_SERVICE, show_exams=True)


@role_required("professor")
def correct_answer(correction_id):
    return forward(CORRECTION_SERVICE, show_exams=True)


@role_required("professor")
def correction_image(correction_id):
    return forward(CORRECTION_SERVICE)


@role_required("student")
def list_enrollments():
    return forward(ADMIN_SERVICE)


@role_required("student")
def list_grades():
    return forward(GRADES_SERVICE)


@role_required("student")
def list_resolutions():
    return forward(CORRECTION_SERVICE)


@role_required("student")
def show_resolution(sheet_id):
    return forward(CORRECTION_SERVICE)


@role_required("student")
def resolution_pdf(sheet_id):
    return forward(CORRECTION_SERVICE)


@role_required("student")
def resolution_image(sheet_id, question_number):
    return forward(CORRECTION_SERVICE)


@role_required("invigilator")
def attendances_page():
    return forward(PRESENCE_SERVICE, users_role="student")


@role_required("invigilator")
def read_qr_code():
    return forward(PRESENCE_SERVICE)


@role_required("invigilator")
def get_students(exam_id):
    return forward(PRESENCE_SERVICE)


@role_required("invigilator")
def create_attendance():
    return forward(PRESENCE_SERVICE)


@role_required("invigilator")
def delete_attendance(exam_id, student_id):
    return forward(PRESENCE_SERVICE)


def login():
    if request.method == "GET":
        return render_template("login.html")

    number = request.form["number"].strip()
    password = request.form["password"]

    try:
        status, data = call_api(
            "POST", f"{USER_API}/login", {"number": number, "password": password}
        )
    except ServiceUnavailable:
        return render_template(
            "login.html", error="user service unavailable", number=number
        )

    if status != 200:
        error = data.get("error", "login failed")
        return render_template("login.html", error=error, number=number)

    login_user(User(data))

    return redirect("/")


def logout():
    try:
        logout_user()
    except ServiceUnavailable:
        session.clear()

    return redirect("/login")


def service_unavailable(error):
    return render_template("login.html", error="user service unavailable"), 503
