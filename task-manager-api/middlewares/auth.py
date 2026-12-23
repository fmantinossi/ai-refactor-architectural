"""Autenticação por Bearer token e autorização por papel."""
from functools import wraps

from flask import g, request

from config.settings import ADMIN_ROLE
from services.token_service import read_token
from utils.errors import AuthenticationError, ForbiddenError


def current_user():
    """Usuário do token (dict com id e role) ou None, sem lançar erro."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return read_token(header[len("Bearer "):])


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            raise AuthenticationError("Autenticação necessária")
        g.current_user = user
        return view(*args, **kwargs)
    return wrapper


def self_or_admin_required(view):
    """Só o dono do recurso (<user_id> da rota) ou um admin."""
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != ADMIN_ROLE and g.current_user["id"] != kwargs["user_id"]:
            raise ForbiddenError("Acesso negado")  # antes do 404: não revela quais ids existem
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            raise AuthenticationError("Autenticação necessária")
        if user["role"] != ADMIN_ROLE:
            raise ForbiddenError("Acesso restrito a administradores")
        g.current_user = user
        return view(*args, **kwargs)
    return wrapper
