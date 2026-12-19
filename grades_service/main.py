from flask import Flask

from request_log import log_request
from settings import session
from urls import register_urls

app = Flask(__name__)
app.after_request(log_request)
register_urls(app)


@app.teardown_appcontext
def remove_session(exception=None):
    session.remove()


if __name__ == "__main__":
    # only the proxy and the other services can access this service
    app.run(host="127.0.0.1", port=5007, debug=True)
