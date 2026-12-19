from io import BytesIO

from flask import abort, redirect, render_template, request, send_file

import models
import utils
from settings import MAX_GRADE, QUESTIONS


def index():
    return redirect("/corrections")


def list_assignments():
    try:
        exams = utils.get_exams()
        professors = utils.get_professors()
    except utils.ServiceUnavailable:
        error = "could not get the exams and the professors"
        return render_template("list_assignments.html", error=error), 503

    return render_template(
        "list_assignments.html",
        assignments=models.ProfessorAssignment.all(),
        exams=exams,
        professors=professors,
    )


def assign_professor():
    try:
        exams = utils.get_exams()
        professors = utils.get_professors()
    except utils.ServiceUnavailable:
        error = "could not get the exams and the professors"
        return render_assign_page({}, {}, error=error), 503

    if request.method == "GET":
        return render_assign_page(exams, professors)
    else:
        exam_id = request.form.get("exam_id", type=int)
        question_number = request.form.get("question_number", type=int)
        professor_id = request.form.get("professor_id", type=int)

        if exam_id not in exams:
            error = "select an exam"
        elif professor_id not in professors:
            error = "select a professor"
        else:
            error = models.ProfessorAssignment.validate(
                exam_id, question_number, professor_id
            )

        if error:
            return render_assign_page(
                exams,
                professors,
                error=error,
                exam_id=exam_id,
                question_number=question_number,
                professor_id=professor_id,
            )

        models.ProfessorAssignment.assign(exam_id, question_number, professor_id)

        return redirect("/assignments")


def render_assign_page(exams, professors, **values):
    # used by the page to show who is already assigned in the selected exam
    assignments = []
    for assignment in models.ProfessorAssignment.all():
        assignments.append(
            {
                "exam_id": assignment.exam_id,
                "question_number": assignment.question_number,
                "professor_id": assignment.professor_id,
                "professor_name": professors.get(assignment.professor_id, "unknown"),
            }
        )

    return render_template(
        "assign_professor.html",
        exams=exams,
        professors=professors,
        assignments=assignments,
        questions=QUESTIONS,
        **values,
    )


def list_scans():
    return render_template("list_scans.html", scans=models.ExamCorrectionPdf.all())


def upload_scan():
    if request.method == "GET":
        return render_template("upload_scan.html")
    else:
        exam_id_text = request.form["exam_id"]
        exam_id = utils.parse_int(exam_id_text)
        file = request.files.get("pdf")

        error = models.ExamCorrectionPdf.validate(exam_id)
        if error is None and not file:
            error = "no PDF file given"

        if error is None:
            pdf = file.read()
            try:
                pages = utils.split_scan(pdf)
            except ValueError as err:
                error = str(err)

        if error is None:
            sheet_ids = []
            for sheet_id, _, _ in pages:
                sheet_ids.append(sheet_id)

            uploaded = models.QuestionCorrection.uploaded_sheets(sheet_ids)
            if uploaded:
                error = f"sheet(s) already uploaded: {', '.join(map(str, uploaded))}"

        if error:
            return render_template(
                "upload_scan.html", error=error, exam_id=exam_id_text
            )

        models.ExamCorrectionPdf.create(exam_id, pdf, pages)

        return redirect("/scans")


def download_scan(exam_pdf_id):
    exam_pdf = models.ExamCorrectionPdf.get(exam_pdf_id)

    if exam_pdf is None:
        abort(404)

    return send_file(
        BytesIO(exam_pdf.pdf),
        mimetype="application/pdf",
        download_name=f"scan-{exam_pdf.id}.pdf",
    )


# the user that made the request, identified by the proxy
def current_user_id():
    return request.headers.get("X-User-Id", type=int)


# professors can only access the answers of the questions assigned to them
def get_assigned_correction(correction_id):
    correction = models.QuestionCorrection.get(correction_id)
    if correction is None:
        abort(404)

    assignment = models.ProfessorAssignment.get(
        correction.exam_pdf.exam_id, correction.question_number
    )
    if assignment is None or assignment.professor_id != current_user_id():
        abort(403)

    return correction


def list_pending():
    return render_template(
        "list_corrections.html",
        title="Answers to Correct",
        corrections=models.QuestionCorrection.for_professor(current_user_id(), False),
    )


def list_corrected():
    return render_template(
        "list_corrections.html",
        title="Corrected Answers",
        corrections=models.QuestionCorrection.for_professor(current_user_id(), True),
    )


def correct_answer(correction_id):
    correction = get_assigned_correction(correction_id)

    if request.method == "GET":
        return render_template(
            "correct_answer.html", correction=correction, max_grade=MAX_GRADE
        )
    else:
        grade_text = request.form["grade"]
        grade = utils.parse_grade(grade_text)

        error = models.QuestionCorrection.validate_grade(grade)

        if error:
            return render_template(
                "correct_answer.html",
                correction=correction,
                max_grade=MAX_GRADE,
                error=error,
                grade_text=grade_text,
            )

        correction.correct(grade)

        return redirect("/corrections")


def correction_image(correction_id):
    correction = get_assigned_correction(correction_id)

    return send_file(BytesIO(correction.image), mimetype="image/png")


def list_resolutions():
    return render_template(
        "list_resolutions.html",
        sheets=models.QuestionCorrection.sheets(),
        questions=QUESTIONS,
    )


def show_resolution(sheet_id):
    corrections = models.QuestionCorrection.for_sheet(sheet_id)
    if not corrections:
        abort(404)

    total = 0
    for correction in corrections:
        if not correction.evaluated:
            total = None
            break

        total += correction.grade

    return render_template(
        "show_resolution.html", sheet_id=sheet_id, corrections=corrections, total=total
    )
