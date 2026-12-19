import datetime

from settings import FIELDS, LOG_FILE


# one line for each request:
# 2026-12-19 21:00:00 | client=proxy | server=admin | endpoint=GET /exams | user=1 | ...
def write_log(data):
    values = [datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    for field in FIELDS:
        # without line breaks and separators, so a request cannot create false lines
        value = " ".join(str(data[field]).replace("|", "/").split())
        values.append(f"{field}={value}")

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(" | ".join(values) + "\n")
