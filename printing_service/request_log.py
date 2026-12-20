from xml.parsers.expat import ExpatError
from xmlrpc import client
import requests
from flask import request
from settings import LOG_API, SERVICE_NAME


def get_resource():
    if request.method == "POST":
        try:
            params, function = client.loads(request.get_data())
            return f"{function}({params[0]})"
        except (client.Error, ExpatError, IndexError):
            pass

    return request.path


def log_request(response):
    data = {
        "client": request.headers.get("Client", f"browser {request.remote_addr}"),
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": request.headers.get("User-Id", "-"),
        "resource": get_resource(),
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        pass

    return response
