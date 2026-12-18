"""Tokens assinados (itsdangerous, já dependência do Flask) no lugar do token falso."""
from flask import current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from config.settings import Settings

_SALT = "task-manager-auth"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=_SALT)


def issue_token(user):
    return _serializer().dumps({"id": user.id, "role": user.role})


def read_token(token):
    """Retorna o payload do token ou None se for inválido/expirado."""
    try:
        return _serializer().loads(token, max_age=Settings.TOKEN_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None
