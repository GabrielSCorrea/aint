from xmlrpc import client

from flask import abort, jsonify, redirect, render_template, request

import models
import utils
from settings import ALREADY_PRINTED_FAULT, PRINTING_API


def index():
    return redirect("/exams")


def list_exams():
    return render_template("list_exams.html", exams=models.Exam.all())


def schedule_exam():
    if request.method == "GET":
        return render_template("schedule_exam.html")
    else:
        date = request.form["date"]
        course = " ".join(request.form["course"].split())

        error = models.Exam.validate(date, course)

        if error:
            return render_template(
                "schedule_exam.html", error=error, date=date, course=course
            )

        models.Exam.create(date, course)

        return redirect("/exams")


def enroll_exam(exam_id):
    exam = models.Exam.get(exam_id)

    if exam is None:
        abort(404)

    try:
        students = utils.get_users("student")
    except utils.ServiceUnavailable:
        return render_enroll_page(exam, {}, error="user service unavailable"), 503

    try:
        printed = bool(utils.get_sheet_ids(exam.id))
    except utils.ServiceUnavailable:
        error = "printing service unavailable"
        return render_enroll_page(exam, students, closed=True, error=error), 503

    # each enrolled student needs a sheet, so the enrollment closes when they are printed
    if printed:
        error = "the sheets were already printed, no more students can be enrolled"
        return render_enroll_page(exam, students, closed=True, error=error)

    if request.method == "GET":
        return render_enroll_page(exam, students)
    else:
        student_ids = request.form.getlist("student_ids", type=int)

        if not student_ids:
            return render_enroll_page(exam, students, error="no students selected")

        for student_id in student_ids:
            if student_id not in students:
                error = f"there is no student with id {student_id}"
                return render_enroll_page(exam, students, error=error)

        new_names = []
        for student_id in models.Enrollment.bulk_create(exam.id, student_ids):
            new_names.append(students[student_id])

        return render_enroll_page(exam, students, new_names=new_names)


def render_enroll_page(exam, students, **values):
    enrolled_ids = []
    for enrollment in exam.enrollments:
        enrolled_ids.append(enrollment.student_id)

    return render_template(
        "enroll_exam.html",
        exam=exam,
        students=students,
        enrolled_ids=enrolled_ids,
        **values,
    )


def order_printing(exam_id):
    exam = models.Exam.get(exam_id)
    if exam is None:
        abort(404)

    if request.method == "GET":
        return render_template("order_printing.html", exam=exam)

    if not exam.enrollments:
        return render_template(
            "order_printing.html", exam=exam, error="no students enrolled"
        )

    # the proxy forwards this path to the printing service
    pdf_url = f"/exams/{exam.id}/pdf"
    proxy = client.ServerProxy(PRINTING_API)
    try:
        sheet_ids = proxy.print_exam(
            exam.id, exam.date.isoformat(), exam.course, len(exam.enrollments)
        )
    except client.Fault as err:
        if err.faultCode == ALREADY_PRINTED_FAULT:
            return render_template(
                "order_printing.html", exam=exam, error=err.faultString, pdf_url=pdf_url
            )

        error = err.faultString
    except (client.ProtocolError, OSError):
        error = "printing service unavailable"
    else:
        return render_template(
            "order_printing.html", exam=exam, sheet_ids=sheet_ids, pdf_url=pdf_url
        )

    return render_template("order_printing.html", exam=exam, error=error)


def list_enrollments():
    student_id = request.headers.get("X-User-Id", type=int)

    return render_template(
        "list_enrollments.html",
        enrollments=models.Enrollment.for_student(student_id),
    )


def get_exams():
    exams = []
    for exam in models.Exam.all():
        exams.append(
            {"id": exam.id, "date": exam.date.isoformat(), "course": exam.course}
        )

    return jsonify(exams)


def get_exam_students(exam_id):
    exam = models.Exam.get(exam_id)
    if exam is None:
        return jsonify(error="exam not found"), 404

    try:
        names = utils.get_users("student")
    except utils.ServiceUnavailable:
        return jsonify(error="user service unavailable"), 503

    students = []
    for enrollment in exam.enrollments:
        student_id = enrollment.student_id
        if student_id in names:
            students.append({"id": student_id, "name": names[student_id]})

    return jsonify(students)


def get_exam_sheets(exam_id):
    if models.Exam.get(exam_id) is None:
        return jsonify(error="exam not found"), 404

    try:
        return jsonify(utils.get_sheet_ids(exam_id))
    except utils.ServiceUnavailable:
        return jsonify(error="printing service unavailable"), 503


def get_professors():
    try:
        names = utils.get_users("professor")
    except utils.ServiceUnavailable:
        return jsonify(error="user service unavailable"), 503

    professors = []
    for professor_id, name in names.items():
        professors.append({"id": professor_id, "name": name})

    return jsonify(professors)


# the exams where the student is enrolled, with the sheet that was used in each one
def get_student_exams(student_id):
    try:
        sheets = utils.get_student_sheets(student_id)
    except utils.ServiceUnavailable:
        return jsonify(error="presence service unavailable"), 503

    exams = []
    for enrollment in models.Enrollment.for_student(student_id):
        exam = enrollment.exam
        exams.append(
            {
                "id": exam.id,
                "date": exam.date.isoformat(),
                "course": exam.course,
                "sheet_id": sheets.get(exam.id),
            }
        )

    return jsonify(exams)
