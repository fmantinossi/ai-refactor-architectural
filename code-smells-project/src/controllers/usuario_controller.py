"""Fluxo dos casos de uso de usuários e login."""
from src.models import usuario_model
from src.services.token_service import emitir_token
from src.utils.errors import AuthenticationError, NotFoundError
from src.utils.validators import validate_login, validate_usuario


def listar():
    return {"dados": usuario_model.listar(), "sucesso": True}, 200


def buscar(usuario_id):
    usuario = usuario_model.buscar_por_id(usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return {"dados": usuario, "sucesso": True}, 200


def criar(dados):
    nome, email, senha = validate_usuario(dados)
    return {"dados": {"id": usuario_model.criar(nome, email, senha)}, "sucesso": True}, 201


def login(dados):
    email, senha = validate_login(dados)
    usuario = usuario_model.autenticar(email, senha)
    if not usuario:
        raise AuthenticationError("Email ou senha inválidos", sucesso=False)
    return {"dados": usuario, "sucesso": True, "mensagem": "Login OK",
            "token": emitir_token(usuario)}, 200
