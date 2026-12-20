import models


def parse_users_text(text):
    users = []
    errors = []
    numbers = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue

        fields = []
        for field in line.split(","):
            fields.append(field.strip())

        if len(fields) != 4:
            errors.append(f"line {line_number}: expected number,name,password,role")
            continue

        number, name, password, role = fields
        role = role.lower()

        error = models.User.validate(number, name, password, role)
        if error is None and number in numbers:
            error = f"card number '{number}' is repeated in the list"

        if error:
            errors.append(f"line {line_number}: {error}")
        else:
            users.append((number, name, password, role))
            numbers.append(number)

    return users, errors
