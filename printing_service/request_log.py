from xml.parsers.expat import ExpatError
from xmlrpc import client

import requests
from flask import request

from settings import LOG_API, SERVICE_NAME


# the function and the exam of the XML-RPC calls, as they all use the same path
def get_resource():
    if request.method == "POST":
        try:
            params, function = client.loads(request.get_data())
            return f"{function}({params[0]})"
        except (client.Error, ExpatError, IndexError):
            pass

    return request.path


# sends the request that was received to the log service
def log_request(response):
    data = {
        "client": request.headers.get("X-Client", f"browser {request.remote_addr}"),
        "server": SERVICE_NAME,
        "endpoint": f"{request.method} {request.url_rule or request.path}",
        "user": request.headers.get("X-User-Id", "-"),
        "resource": get_resource(),
        "status": response.status_code,
    }

    try:
        requests.post(f"{LOG_API}/logs", json=data, timeout=1)
    except requests.RequestException:
        # the system works without the log service
        pass

    return response
