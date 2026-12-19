from flask import Flask

from urls import register_urls

app = Flask(__name__)
register_urls(app)


if __name__ == "__main__":
    # only the proxy and the other services can access this service
    app.run(host="127.0.0.1", port=5008, debug=True)
