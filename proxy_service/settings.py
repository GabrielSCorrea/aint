from os import environ

SECRET_KEY = environ.get("SECRET_KEY", "dev-secret-key")

USER_SERVICE = "http://localhost:5001"
USER_API = USER_SERVICE + "/api"

ADMIN_SERVICE = "http://localhost:5002"
ADMIN_API = ADMIN_SERVICE + "/api"
CORRECTION_SERVICE = "http://localhost:5004"
PRESENCE_SERVICE = "http://localhost:5005"
GRADES_SERVICE = "http://localhost:5007"

SERVICE_NAME = "proxy_service"
LOG_API = "http://localhost:5008/api"
