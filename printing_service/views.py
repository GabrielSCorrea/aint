from io import BytesIO
from xmlrpc.client import Binary, Fault

from flask import abort, redirect, render_template, send_file

import models
import utils
from settings import ALREADY_PRINTED_FAULT, INVALID_DATA_FAULT, NOT_PRINTED_FAULT


def index():
    return redirect("/exams")


def list_exams():
    return render_template("list_exams.html", exams=models.ResolutionSheet.exams())


# returns None if the exam was not printed
def make_exam_pdf(exam_id):
    pdfs = []
    for sheet in models.ResolutionSheet.for_exam(exam_id):
        pdfs.append(sheet.pdf)

    return utils.merge_pdfs(pdfs) if pdfs else None


def download_exam_pdf(exam_id):
    pdf = make_exam_pdf(exam_id)
    if pdf is None:
        abort(404)

    return send_file(
        BytesIO(pdf),
        mimetype="application/pdf",
        download_name=f"exam-{exam_id}.pdf",
    )


def print_exam(exam_id, date, course, sheets_num):
    error = models.ResolutionSheet.validate(exam_id, date, course, sheets_num)

    if error:
        raise Fault(INVALID_DATA_FAULT, error)

    if models.ResolutionSheet.is_printed(exam_id):
        error = f"exam {exam_id} already has resolution sheets"
        raise Fault(ALREADY_PRINTED_FAULT, error)

    return models.ResolutionSheet.bulk_create(exam_id, date, course, sheets_num)


def get_sheet_ids(exam_id):
    return models.ResolutionSheet.ids_for_exam(exam_id)


def get_exam_pdf(exam_id):
    pdf = make_exam_pdf(exam_id)
    if pdf is None:
        raise Fault(NOT_PRINTED_FAULT, f"exam {exam_id} was not printed")

    return Binary(pdf)
