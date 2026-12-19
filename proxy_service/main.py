from flask import Flask

from auth import login_manager
from request_log import log_request, remember_user
from settings import SECRET_KEY
from urls import register_urls
from utils import ServiceUnavailable
from views import service_unavailable

app = Flask(__name__)
app.secret_key = SECRET_KEY
# without the context processor, rendering the error page does not call the user service again
login_manager.init_app(app, add_context_processor=False)
app.register_error_handler(ServiceUnavailable, service_unavailable)
app.before_request(remember_user)
app.after_request(log_request)
register_urls(app)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5006, debug=True)
