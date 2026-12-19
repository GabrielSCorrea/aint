import requests

from settings import SERVICE_NAME


class ServiceUnavailable(Exception):
    pass


def call_api(method, url, data=None, user_id=None):
    headers = {"X-Client": SERVICE_NAME}
    if user_id is not None:
        headers["X-User-Id"] = str(user_id)

    try:
        response = requests.request(method, url, json=data, headers=headers, timeout=5)
    except requests.RequestException as err:
        raise ServiceUnavailable() from err

    try:
        payload = response.json()
    except ValueError:
        payload = {}

    return response.status_code, payload


# sends the request of the browser to a service, with the identification of the user
def forward_request(service, request, user):
    headers = {
        "X-Client": SERVICE_NAME,
        "X-User-Id": str(user.id),
        "X-User-Role": user.role,
    }
    if request.content_type:
        headers["Content-Type"] = request.content_type

    try:
        # printing the sheets and reading the scans can take some time
        return requests.request(
            request.method,
            service + request.path,
            params=request.query_string,
            data=request.get_data(),
            headers=headers,
            allow_redirects=False,
            timeout=120,
        )
    except requests.RequestException as err:
        raise ServiceUnavailable() from err
