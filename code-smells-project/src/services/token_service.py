"""Tokens assinados (itsdangerous, dependência do Flask) emitidos no login."""
from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer

from src.config.settings import Settings

_SALT = "loja-auth"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=_SALT)


def emitir_token(usuario):
    return _serializer().dumps({"id": usuario["id"], "tipo": usuario["tipo"]})


def ler_token(token):
    """Payload do token, ou None se inválido/expirado."""
    try:
        return _serializer().loads(token, max_age=Settings.TOKEN_MAX_AGE_SECONDS)
    except BadSignature:  # SignatureExpired é subclasse
        return None
