from flask import jsonify, request

import utils
from settings import FIELDS


# used by all the services, for each request that they receive
def create_log():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="invalid JSON"), 400

    for field in FIELDS:
        if field not in data:
            return jsonify(error=f"{field} is missing"), 400

    utils.write_log(data)

    return jsonify(data), 201
