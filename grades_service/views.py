from flask import jsonify, redirect, render_template, request

import models
import utils
from settings import MAX_GRADE, QUESTIONS


def index():
    return redirect("/grades")


# the exams of the student that made the request, identified by the proxy
def list_grades():
    student_id = request.headers.get("X-User-Id", type=int)

    try:
        exams = utils.get_student_exams(student_id)
    except utils.ServiceUnavailable:
        error = "could not get your exams, try again later"
        return render_template("list_grades.html", error=error), 503

    for exam in exams:
        exam["corrected"] = 0
        exam["total"] = 0
        if exam["sheet_id"] is not None:
            for exam_grade in models.ExamGrade.for_sheet(exam["sheet_id"]):
                exam["corrected"] += 1
                exam["total"] += exam_grade.grade

    return render_template(
        "list_grades.html",
        exams=exams,
        questions=QUESTIONS,
        max_total=QUESTIONS * MAX_GRADE,
    )


# used by the correction service when a professor grades an answer
def save_grade(sheet_id, question_number):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="invalid JSON"), 400

    exam_id = data.get("exam_id")
    grade = data.get("grade")

    error = models.ExamGrade.validate(question_number, exam_id, grade)
    if error:
        return jsonify(error=error), 400

    models.ExamGrade.save(sheet_id, question_number, exam_id, grade)

    return jsonify(
        sheet_id=sheet_id, question_number=question_number, exam_id=exam_id, grade=grade
    )


# used by the dashboard of the admin service
def get_sheets():
    sheets = []
    for sheet_id, exam_id, graded in models.ExamGrade.sheets():
        sheets.append(
            {
                "sheet_id": sheet_id,
                "exam_id": exam_id,
                "corrected": graded == QUESTIONS,
            }
        )

    return jsonify(sheets)
