import requests
from flask import request

from settings import LOG_API, SERVICE_NAME


# identifies this service and the user in the requests to the other services
def internal_headers():
    headers = {"X-Client": SERVICE_NAME}
    if "X-User-Id" in request.headers:
        headers["X-User-Id"] = request.headers["X-User-Id"]

    return headers


# sends the request that was received to the log service
def log_request(response):
    data = {
        "client": request.headers.get("X-Client", f"browser {request.remote_addr}"),
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": request.headers.get("X-User-Id", "-"),
        "resource": request.path,
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        # the system works without the log service
        pass

    return response
