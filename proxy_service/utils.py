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


# sends the request of the browser to a service, with the identification of the user
def forward_request(service, request, user):
    headers = {"X-User-Id": str(user.id), "X-User-Role": user.role}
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
