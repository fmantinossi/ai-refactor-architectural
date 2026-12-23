"""Autenticação por Bearer token e autorização. /admin/* usa o token da configuração."""
import hmac
from functools import wraps

from flask import g, request

from src.config.settings import TIPO_ADMIN, Settings
from src.services.token_service import ler_token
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


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        usuario = ler_token(header[len("Bearer "):]) if header.startswith("Bearer ") else None
        if not usuario:
            raise AuthenticationError("Autenticação necessária", sucesso=False)
        g.usuario = usuario
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.usuario["tipo"] != TIPO_ADMIN:
            raise ForbiddenError("Acesso restrito a administradores", sucesso=False)
        return view(*args, **kwargs)
    return wrapper


def self_or_admin_required(view):
    """Só o dono do recurso (<usuario_id> da rota) ou um admin."""
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.usuario["tipo"] != TIPO_ADMIN and g.usuario["id"] != kwargs["usuario_id"]:
            raise ForbiddenError("Acesso negado", sucesso=False)  # antes do 404: não revela ids
        return view(*args, **kwargs)
    return wrapper
