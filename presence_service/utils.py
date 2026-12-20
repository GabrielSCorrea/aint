import re

import cv2
import numpy as np
import requests

from request_log import internal_headers
from settings import ADMIN_API


class ServiceUnavailable(Exception):
    pass


# returns None if the resource does not exist
def call_admin(path):
    try:
        response = requests.get(
            ADMIN_API + path, headers=internal_headers(), timeout=10
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()

        return response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err


# returns None if the exam does not exist
def get_exam(exam_id):
    for exam in call_admin("/exams"):
        if exam["id"] == exam_id:
            return exam

    return None


# the ids of the students enrolled in the exam
def get_student_ids(exam_id):
    return call_admin(f"/exams/{exam_id}/students")


def get_sheet_ids(exam_id):
    return call_admin(f"/exams/{exam_id}/sheets")


# the different QR codes in the photo, as each page has the same code in every corner
def read_qr_codes(photo):
    if not photo:
        return []

    image = cv2.imdecode(np.frombuffer(photo, dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None:
        return []

    _, values, _, _ = cv2.QRCodeDetector().detectAndDecodeMulti(image)

    codes = []
    for value in values:
        if value and value not in codes:
            codes.append(value)

    return codes


# the QR codes of the sheets have the exam and the sheet, for example 1-12
# returns the exam id, the sheet id and the error
def read_sheet(photo):
    codes = read_qr_codes(photo)

    if not codes:
        return None, None, "could not read the QR code, try another photo"
    if len(codes) > 1:
        error = "the photo has more than one QR code, show only one sheet"
        return None, None, error

    match = re.fullmatch(r"([0-9]+)-([0-9]+)", codes[0])
    if not match:
        return None, None, "this is not the QR code of a resolution sheet"

    return int(match[1]), int(match[2]), None
