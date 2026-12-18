"""Autorização das rotas administrativas via token da configuração."""
import hmac
from functools import wraps

from flask import request

from src.config.settings import Settings
from src.utils.errors import AuthenticationError, ForbiddenError


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not Settings.ADMIN_TOKEN:
            raise ForbiddenError("Endpoints administrativos desabilitados")
        enviado = request.headers.get("X-Admin-Token", "")
        if not hmac.compare_digest(enviado, Settings.ADMIN_TOKEN):
            raise AuthenticationError("Token administrativo inválido")
        return view(*args, **kwargs)
    return wrapper
