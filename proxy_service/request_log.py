import requests
from flask import g, request, session

from settings import LOG_API, SERVICE_NAME


# read before the request because the logout clears it
def remember_user():
    g.user_id = session.get("_user_id")


# sends the request that was received to the log service
def log_request(response):
    data = {
        "client": f"browser {request.remote_addr}",
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": session.get("_user_id") or g.get("user_id") or "-",
        "resource": request.path,
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        # the system works without the log service
        pass

    return response
