import cv2
import numpy as np
import requests

from settings import ADMIN_API


class ServiceUnavailable(Exception):
    pass


# returns None if the resource does not exist
def call_admin(path):
    try:
        response = requests.get(ADMIN_API + path, timeout=10)
        if response.status_code == 404:
            return None
        response.raise_for_status()

        return response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err


def get_exams():
    return call_admin("/exams")


# the name of the students enrolled in the exam, by id
def get_students(exam_id):
    users = call_admin(f"/exams/{exam_id}/students")
    if users is None:
        return None

    students = {}
    for user in users:
        students[user["id"]] = user["name"]

    return students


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


# returns the sheet id and the error
def read_sheet_id(photo):
    codes = read_qr_codes(photo)

    if not codes:
        return None, "could not read the QR code, try another photo"
    if len(codes) > 1:
        return None, "the photo has more than one QR code, show only one sheet"
    if not codes[0].isdecimal():
        return None, "this is not the QR code of a resolution sheet"

    return int(codes[0]), None
