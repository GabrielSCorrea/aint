import datetime
from settings import FIELDS, LOG_FILE


def write_log(data):
    values = [datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    for field in FIELDS:
        value = " ".join(str(data[field]).replace("|", "/").split())
        values.append(f"{field}={value}")

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(" | ".join(values) + "\n")
