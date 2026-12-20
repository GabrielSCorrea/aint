from os import path

LOG_FILE = path.join(path.dirname(path.abspath(__file__)), "requests.log")

FIELDS = ["client", "server", "endpoint", "user", "resource", "status"]
