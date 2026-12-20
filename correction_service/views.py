from io import BytesIO

from flask import abort, jsonify, redirect, render_template, request, send_file

import models
import utils
from settings import MAX_GRADE, QUESTIONS


def index():
    return redirect("/corrections")


# the professors are only identified by the id, the proxy verifies the ids and shows the names
def list_assignments():
    return render_template(
        "list_assignments.html",
        assignments=models.ProfessorAssignment.all(),
        exams=utils.get_exams(),
    )


def assign_professor():
    exams = utils.get_exams()

    if request.method == "GET":
        return render_assign_page(exams)
    else:
        exam_id = request.form.get("exam_id", type=int)
        question_number = request.form.get("question_number", type=int)
        professor_id = request.form.get("professor_id", type=int)

        if exam_id not in exams:
            error = "select an exam"
        elif professor_id is None:
            error = "select a professor"
        else:
            error = models.ProfessorAssignment.validate(
                exam_id, question_number, professor_id
            )

        if error:
            return render_assign_page(
                exams,
                error=error,
                exam_id=exam_id,
                question_number=question_number,
                professor_id=professor_id,
            )

        models.ProfessorAssignment.assign(exam_id, question_number, professor_id)

        return redirect("/assignments")


def render_assign_page(exams, **values):
    # used by the page to show who is already assigned in the selected exam
    assignments = []
    for assignment in models.ProfessorAssignment.all():
        assignments.append(
            {
                "exam_id": assignment.exam_id,
                "question_number": assignment.question_number,
                "professor_id": assignment.professor_id,
            }
        )

    return render_template(
        "assign_professor.html",
        exams=exams,
        assignments=assignments,
        questions=QUESTIONS,
        **values,
    )


def list_scans(error=None):
    return render_template(
        "list_scans.html",
        scans=models.ExamCorrectionPdf.all(),
        exams=utils.get_exams(),
        error=error,
    )


# a graded scan cannot be removed, as its grades are also in the grades service
def remove_scan(exam_pdf_id):
    exam_pdf = models.ExamCorrectionPdf.get(exam_pdf_id)
    if exam_pdf is None:
        abort(404)

    if exam_pdf.is_graded:
        return list_scans(error="this scan already has graded answers")

    exam_pdf.delete()

    return redirect("/scans")


# the sheets must be from the selected exam, assigned to a student and not be uploaded yet
def validate_sheets(exam_id, sheet_ids):
    try:
        exam_sheet_ids = utils.get_sheet_ids(exam_id)
        assigned_sheet_ids = utils.get_assigned_sheet_ids(exam_id)
    except utils.ServiceUnavailable:
        return "could not verify the sheets, try again later"

    wrong = []
    for sheet_id in sheet_ids:
        if sheet_id not in exam_sheet_ids:
            wrong.append(sheet_id)

    if wrong:
        return f"sheet(s) not from the selected exam: {', '.join(map(str, wrong))}"

    uploaded = models.QuestionCorrection.uploaded_sheets(sheet_ids)
    if uploaded:
        return f"sheet(s) already uploaded: {', '.join(map(str, uploaded))}"

    # without the student nobody would see the grades, so the sheets are shown by page
    pages = []
    for position, sheet_id in enumerate(sheet_ids):
        if sheet_id not in assigned_sheet_ids:
            first_page = position * QUESTIONS + 1
            pages.append(f"{first_page}-{first_page + QUESTIONS - 1}")

    if pages:
        return f"pages without a student, the invigilator must register them first: {', '.join(pages)}"

    return None


def upload_scan():
    try:
        exams = utils.get_exams()
    except utils.ServiceUnavailable:
        error = "could not get the exams"
        return render_template("upload_scan.html", exams={}, error=error), 503

    if request.method == "GET":
        return render_template("upload_scan.html", exams=exams)
    else:
        exam_id = request.form.get("exam_id", type=int)
        file = request.files.get("pdf")

        error = None
        if exam_id not in exams:
            error = "select an exam"
        elif not file:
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
                if sheet_id not in sheet_ids:
                    sheet_ids.append(sheet_id)

            error = validate_sheets(exam_id, sheet_ids)

        if error:
            return render_template(
                "upload_scan.html", exams=exams, error=error, exam_id=exam_id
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
    return request.headers.get("User-Id", type=int)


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

        # the grade is only saved here if the grades service saved it
        if error is None:
            try:
                utils.send_grade(correction, grade)
            except utils.ServiceUnavailable:
                error = "it was not possible to save the grade, try again later"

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


# students can only access their own resolutions, after all the questions are corrected
def get_student_resolution(sheet_id):
    for exam in utils.get_student_exams(current_user_id()):
        if exam["sheet_id"] == sheet_id:
            break
    else:
        abort(403)

    corrections = models.QuestionCorrection.for_sheet(sheet_id)
    if not is_corrected(corrections):
        abort(403)

    return exam, corrections


def is_corrected(corrections):
    if len(corrections) != QUESTIONS:
        return False

    return all(correction.evaluated for correction in corrections)


def list_resolutions():
    resolutions = []
    for exam in utils.get_student_exams(current_user_id()):
        if exam["sheet_id"] is not None:
            corrections = models.QuestionCorrection.for_sheet(exam["sheet_id"])
            exam["corrected"] = is_corrected(corrections)
            resolutions.append(exam)

    return render_template("list_resolutions.html", resolutions=resolutions)


def show_resolution(sheet_id):
    exam, corrections = get_student_resolution(sheet_id)

    total = 0
    for correction in corrections:
        total += correction.grade

    return render_template(
        "show_resolution.html",
        exam=exam,
        corrections=corrections,
        total=total,
        max_grade=MAX_GRADE,
        max_total=QUESTIONS * MAX_GRADE,
    )


def resolution_image(sheet_id, question_number):
    _, corrections = get_student_resolution(sheet_id)
    for correction in corrections:
        if correction.question_number == question_number:
            return send_file(BytesIO(correction.image), mimetype="image/png")

    abort(404)


def resolution_pdf(sheet_id):
    _, corrections = get_student_resolution(sheet_id)

    images = []
    for correction in corrections:
        images.append(correction.image)

    return send_file(
        BytesIO(utils.make_resolution_pdf(images)),
        mimetype="application/pdf",
        download_name=f"exam-{sheet_id}.pdf",
    )


# used by the dashboard of the admin service
def get_sheets():
    sheets = []
    for sheet_id, exam_id, pages in models.QuestionCorrection.sheets():
        sheets.append(
            {"sheet_id": sheet_id, "exam_id": exam_id, "complete": pages == QUESTIONS}
        )

    return jsonify(sheets)


def service_unavailable(error):
    return render_template("unavailable.html"), 503
