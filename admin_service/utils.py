import requests

from settings import USER_API


class ServiceUnavailable(Exception):
    pass


# the name of every user with the role in the user service, by id
def get_users(role):
    try:
        response = requests.get(f"{USER_API}/users", params={"role": role}, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as err:
        raise ServiceUnavailable() from err

    users = {}
    for user in data:
        users[user["id"]] = user["name"]

    return users
