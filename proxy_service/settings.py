from os import environ

SECRET_KEY = environ.get("SECRET_KEY", "dev-secret-key")

USER_SERVICE = "http://localhost:5001"
USER_API = USER_SERVICE + "/api"
