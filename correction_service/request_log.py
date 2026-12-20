import requests
from flask import request

from settings import LOG_API, SERVICE_NAME


def internal_headers():
    headers = {"Client": SERVICE_NAME}
    if "User-Id" in request.headers:
        headers["User-Id"] = request.headers["User-Id"]

    return headers


def log_request(response):
    data = {
        "client": request.headers.get("Client", f"browser {request.remote_addr}"),
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": request.headers.get("User-Id", "-"),
        "resource": request.path,
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        pass

    return response
