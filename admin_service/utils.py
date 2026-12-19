import requests

from settings import USER_API


class ServiceUnavailable(Exception):
    pass


# the name of every student in the user service, by id
def get_students():
    try:
        response = requests.get(
            f"{USER_API}/users", params={"role": "student"}, timeout=5
        )
        response.raise_for_status()
        users = response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err

    students = {}
    for user in users:
        students[user["id"]] = user["name"]

    return students
