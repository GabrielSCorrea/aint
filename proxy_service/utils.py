import requests


class ServiceUnavailable(Exception):
    pass


def call_api(method, url, data=None):
    try:
        response = requests.request(method, url, json=data, timeout=5)
    except requests.RequestException as err:
        raise ServiceUnavailable() from err

    try:
        payload = response.json()
    except ValueError:
        payload = {}

    return response.status_code, payload
