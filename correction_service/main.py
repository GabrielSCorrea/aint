from flask import Flask

from request_log import log_request
from settings import session
from urls import register_urls
from utils import ServiceUnavailable
from views import service_unavailable

app = Flask(__name__)
app.register_error_handler(ServiceUnavailable, service_unavailable)
app.after_request(log_request)
register_urls(app)


@app.teardown_appcontext
def remove_session(exception=None):
    session.remove()


if __name__ == "__main__":
    # only the proxy and the other services can access this service
    app.run(host="127.0.0.1", port=5004, debug=True)
