import requests

from settings import ADMIN_API


class ServiceUnavailable(Exception):
    pass


# the exams of the student, with the sheet that was used in each one
def get_student_exams(student_id):
    try:
        response = requests.get(f"{ADMIN_API}/students/{student_id}/exams", timeout=10)
        response.raise_for_status()

        return response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err
