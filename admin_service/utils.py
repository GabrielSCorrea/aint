from xmlrpc import client

import requests

from request_log import internal_headers
from settings import (
    CORRECTION_API,
    GRADES_API,
    NOT_PRINTED_FAULT,
    PRESENCE_API,
    PRINTING_API,
)


class ServiceUnavailable(Exception):
    pass


def call_api(url, params=None):
    try:
        response = requests.get(
            url, params=params, headers=internal_headers(), timeout=5
        )
        response.raise_for_status()

        return response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err


# the XML-RPC proxy of the printing service
def get_printing_proxy():
    headers = list(internal_headers().items())

    return client.ServerProxy(PRINTING_API, headers=headers)


# the sheets printed for the exam, empty if it was not printed yet
def get_sheet_ids(exam_id):
    try:
        return get_printing_proxy().get_sheet_ids(exam_id)
    except (client.Error, OSError) as err:
        raise ServiceUnavailable() from err


# the PDF with all the sheets of the exam, None if it was not printed yet
def get_exam_pdf(exam_id):
    try:
        return get_printing_proxy().get_exam_pdf(exam_id).data
    except client.Fault as err:
        if err.faultCode == NOT_PRINTED_FAULT:
            return None
        raise ServiceUnavailable() from err
    except (client.Error, OSError) as err:
        raise ServiceUnavailable() from err


# the sheets of the exam that were linked to a student by the invigilators
def get_linked_sheet_ids(exam_id):
    sheet_ids = []
    for attendance in call_api(f"{PRESENCE_API}/attendances"):
        if attendance["exam_id"] == exam_id:
            sheet_ids.append(attendance["sheet_id"])

    return sheet_ids


# the sheet that the student used in each exam, by exam id
def get_student_sheets(student_id):
    sheets = {}
    for sheet in call_api(f"{PRESENCE_API}/students/{student_id}/sheets"):
        sheets[sheet["exam_id"]] = sheet["sheet_id"]

    return sheets


# the number of sheets of each exam in the other services, by exam id
def get_statistics():
    attended = {}
    for attendance in call_api(f"{PRESENCE_API}/attendances"):
        attended.setdefault(attendance["exam_id"], []).append(attendance["sheet_id"])

    complete = {}
    for sheet in call_api(f"{CORRECTION_API}/sheets"):
        if sheet["complete"]:
            complete.setdefault(sheet["exam_id"], []).append(sheet["sheet_id"])

    corrected = {}
    for sheet in call_api(f"{GRADES_API}/sheets"):
        if sheet["corrected"]:
            corrected.setdefault(sheet["exam_id"], []).append(sheet["sheet_id"])

    return attended, complete, corrected
