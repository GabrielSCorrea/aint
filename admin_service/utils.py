from xmlrpc import client

import requests

from settings import PRESENCE_API, PRINTING_API, USER_API


class ServiceUnavailable(Exception):
    pass


def call_api(url, params=None):
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()

        return response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err


# the sheets printed for the exam, empty if it was not printed yet
def get_sheet_ids(exam_id):
    try:
        return client.ServerProxy(PRINTING_API).get_sheet_ids(exam_id)
    except (client.Error, OSError) as err:
        raise ServiceUnavailable() from err


# the sheet that the student used in each exam, by exam id
def get_student_sheets(student_id):
    sheets = {}
    for sheet in call_api(f"{PRESENCE_API}/students/{student_id}/sheets"):
        sheets[sheet["exam_id"]] = sheet["sheet_id"]

    return sheets


# the name of every user with the role in the user service, by id
def get_users(role):
    users = {}
    for user in call_api(f"{USER_API}/users", {"role": role}):
        users[user["id"]] = user["name"]

    return users
