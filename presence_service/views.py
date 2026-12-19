from flask import jsonify, redirect, render_template, request

import models
import utils


def index():
    return redirect("/attendances")


def attendances_page():
    return render_template("attendances.html")


def get_exams():
    try:
        return jsonify(utils.get_exams())
    except utils.ServiceUnavailable:
        return jsonify(error="could not get the exams"), 503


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
    exam_id = request.form.get("exam_id", type=int)
    student_id = request.form.get("student_id", type=int)
    photo = request.files.get("photo")

    if exam_id is None:
        return jsonify(error="select an exam"), 400
    if student_id is None:
        return jsonify(error="select a student"), 400
    if not photo:
        return jsonify(error="choose a photo of the sheet"), 400

    sheet_id, error = utils.read_sheet_id(photo.read())
    if error:
        return jsonify(error=error), 400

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
