from io import BytesIO
from xmlrpc import client

from flask import abort, jsonify, redirect, render_template, request, send_file

import models
import utils
from settings import ALREADY_PRINTED_FAULT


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


# the students are only identified by the id, the proxy verifies the ids and shows the names
def enroll_exam(exam_id):
    exam = models.Exam.get(exam_id)

    if exam is None:
        abort(404)

    try:
        printed = bool(utils.get_sheet_ids(exam.id))
    except utils.ServiceUnavailable:
        error = "printing service unavailable"
        return render_enroll_page(exam, closed=True, error=error), 503

    # each enrolled student needs a sheet, so the enrollment closes when they are printed
    if printed:
        error = "the sheets were already printed, no more students can be enrolled"
        return render_enroll_page(exam, closed=True, error=error)

    if request.method == "GET":
        return render_enroll_page(exam)
    else:
        student_ids = request.form.getlist("student_ids", type=int)

        if not student_ids:
            return render_enroll_page(exam, error="no students selected")

        new_ids = models.Enrollment.bulk_create(exam.id, student_ids)

        return render_enroll_page(exam, new_ids=new_ids)


def render_enroll_page(exam, **values):
    return render_template(
        "enroll_exam.html", exam=exam, enrolled_ids=exam.student_ids, **values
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

    pdf_url = f"/exams/{exam.id}/pdf"
    proxy = utils.get_printing_proxy()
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


# the PDF is in the printing service, that is only accessed by this service
def download_exam_pdf(exam_id):
    try:
        pdf = utils.get_exam_pdf(exam_id)
    except utils.ServiceUnavailable:
        error = "could not get the PDF, try again later"
        return render_template("unavailable.html", error=error), 503

    if pdf is None:
        abort(404)

    return send_file(
        BytesIO(pdf),
        mimetype="application/pdf",
        download_name=f"exam-{exam_id}.pdf",
    )


def list_enrollments():
    student_id = request.headers.get("X-User-Id", type=int)

    return render_template(
        "list_enrollments.html",
        enrollments=models.Enrollment.for_student(student_id),
    )


def dashboard():
    try:
        attended, complete, corrected = utils.get_statistics()
    except utils.ServiceUnavailable:
        error = "could not get the statistics, try again later"
        return render_template("dashboard.html", error=error), 503

    rows = []
    for exam in models.Exam.all():
        attended_sheets = attended.get(exam.id, [])
        complete_sheets = complete.get(exam.id, [])

        # the sheets of the students that attended, but without all the pages scanned
        missing = 0
        for sheet_id in attended_sheets:
            if sheet_id not in complete_sheets:
                missing += 1

        rows.append(
            {
                "exam": exam,
                "enrolled": len(exam.enrollments),
                "attended": len(attended_sheets),
                "complete": len(complete_sheets),
                "missing": missing,
                "corrected": len(corrected.get(exam.id, [])),
            }
        )

    return render_template("dashboard.html", rows=rows)


def get_exams():
    exams = []
    for exam in models.Exam.all():
        exams.append(
            {"id": exam.id, "date": exam.date.isoformat(), "course": exam.course}
        )

    return jsonify(exams)


# the ids of the enrolled students
def get_exam_students(exam_id):
    exam = models.Exam.get(exam_id)
    if exam is None:
        return jsonify(error="exam not found"), 404

    return jsonify(exam.student_ids)


def get_exam_sheets(exam_id):
    if models.Exam.get(exam_id) is None:
        return jsonify(error="exam not found"), 404

    try:
        return jsonify(utils.get_sheet_ids(exam_id))
    except utils.ServiceUnavailable:
        return jsonify(error="printing service unavailable"), 503


# only the sheets, the students are not revealed to the correction service
def get_exam_linked_sheets(exam_id):
    if models.Exam.get(exam_id) is None:
        return jsonify(error="exam not found"), 404

    try:
        return jsonify(utils.get_linked_sheet_ids(exam_id))
    except utils.ServiceUnavailable:
        return jsonify(error="presence service unavailable"), 503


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
