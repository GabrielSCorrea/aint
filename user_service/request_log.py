import requests
from flask import g, request, session

from settings import LOG_API, SERVICE_NAME


# fix logout
def remember_user():
    g.user_id = session.get("_user_id")


def log_request(response):
    super_user_id = session.get("_user_id") or g.get("user_id") or "-"

    data = {
        "client": request.headers.get("Client", f"browser {request.remote_addr}"),
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": request.headers.get("User-Id", super_user_id),
        "resource": request.path,
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        pass

    return response
