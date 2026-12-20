from flask import jsonify, redirect, render_template, request

import models
import utils


def index():
    return redirect("/attendances")


def attendances_page():
    return render_template("attendances.html")


# receives the photo of a sheet and returns its exam and sheet, that are in the QR code
def read_qr_code():
    photo = request.files.get("photo")
    if not photo:
        return jsonify(error="choose a photo of the sheet"), 400

    exam_id, sheet_id, error = utils.read_sheet(photo.read())
    if error:
        return jsonify(error=error), 400

    try:
        exam = utils.get_exam(exam_id)
        sheet_ids = utils.get_sheet_ids(exam_id)
    except utils.ServiceUnavailable:
        return jsonify(error="could not verify the sheet, try again later"), 503

    if exam is None or sheet_ids is None or sheet_id not in sheet_ids:
        return jsonify(error="this sheet was not printed for any exam"), 400

    attendance = models.Attendance.for_sheet(sheet_id)

    return jsonify(
        exam=exam,
        sheet_id=sheet_id,
        student_id=attendance.student_id if attendance else None,
    )


# the students enrolled in the exam, with the sheet of the ones already registered
def get_students(exam_id):
    try:
        student_ids = utils.get_student_ids(exam_id)
    except utils.ServiceUnavailable:
        return jsonify(error="could not get the students"), 503

    if student_ids is None:
        return jsonify(error="exam not found"), 404

    sheets = {}
    for attendance in models.Attendance.for_exam(exam_id):
        sheets[attendance.student_id] = attendance.sheet_id

    result = []
    for student_id in student_ids:
        result.append({"id": student_id, "sheet_id": sheets.get(student_id)})

    return jsonify(result)


# used by the dashboard of the admin service
def get_attendances():
    attendances = []
    for attendance in models.Attendance.all():
        attendances.append(
            {
                "exam_id": attendance.exam_id,
                "student_id": attendance.student_id,
                "sheet_id": attendance.sheet_id,
            }
        )

    return jsonify(attendances)


def get_student_sheets(student_id):
    sheets = []
    for attendance in models.Attendance.for_student(student_id):
        sheets.append({"exam_id": attendance.exam_id, "sheet_id": attendance.sheet_id})

    return jsonify(sheets)


def create_attendance():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="invalid JSON"), 400

    exam_id = data.get("exam_id")
    sheet_id = data.get("sheet_id")
    student_id = data.get("student_id")

    for value in (exam_id, sheet_id, student_id):
        if type(value) is not int:
            return jsonify(error="the exam, sheet and student are required"), 400

    # nothing is saved if the student and the sheet cannot be verified
    try:
        student_ids = utils.get_student_ids(exam_id)
        sheet_ids = utils.get_sheet_ids(exam_id)
    except utils.ServiceUnavailable:
        return jsonify(error="could not verify the sheet, try again later"), 503

    if student_ids is None or sheet_ids is None:
        return jsonify(error="exam not found"), 404
    if sheet_id not in sheet_ids:
        return jsonify(error=f"sheet {sheet_id} does not belong to this exam"), 400
    if student_id not in student_ids:
        return jsonify(error="this student is not enrolled in this exam"), 400

    attendance = models.Attendance.get(exam_id, student_id)
    if attendance:
        error = f"this student already has sheet {attendance.sheet_id}"
        return jsonify(error=error), 409
    if models.Attendance.for_sheet(sheet_id):
        error = f"sheet {sheet_id} is already assigned to another student"
        return jsonify(error=error), 409

    if not models.Attendance.create(exam_id, student_id, sheet_id):
        return jsonify(error="the student or the sheet was already registered"), 409

    return jsonify(exam_id=exam_id, student_id=student_id, sheet_id=sheet_id), 201


def delete_attendance(exam_id, student_id):
    attendance = models.Attendance.get(exam_id, student_id)

    if not attendance:
        return jsonify(error="attendance not found"), 404

    attendance.delete()

    return "", 204
