from flask import jsonify


def respond(result):
    """Converte (payload, status) retornado pelo controller em resposta JSON."""
    body, status = result
    return jsonify(body), status
