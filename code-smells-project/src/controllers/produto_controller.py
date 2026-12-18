"""Fluxo e regras dos casos de uso de produtos."""
from src.models import produto_model
from src.utils.errors import NotFoundError
from src.utils.validators import parse_busca, validate_produto


def listar():
    return {"dados": produto_model.listar(), "sucesso": True}, 200


def buscar(produto_id):
    produto = produto_model.buscar_por_id(produto_id)
    if not produto:
        raise NotFoundError("Produto não encontrado", sucesso=False)
    return {"dados": produto, "sucesso": True}, 200


def criar(dados):
    campos = validate_produto(dados)
    novo_id = produto_model.criar(**campos)
    return {"dados": {"id": novo_id}, "sucesso": True, "mensagem": "Produto criado"}, 201


def atualizar(produto_id, dados):
    if not produto_model.buscar_por_id(produto_id):
        raise NotFoundError("Produto não encontrado")
    produto_model.atualizar(produto_id, **validate_produto(dados))
    return {"sucesso": True, "mensagem": "Produto atualizado"}, 200


def deletar(produto_id):
    if not produto_model.buscar_por_id(produto_id):
        raise NotFoundError("Produto não encontrado")
    produto_model.deletar(produto_id)
    return {"sucesso": True, "mensagem": "Produto deletado"}, 200


def buscar_por_filtro(args):
    resultados = produto_model.buscar(*parse_busca(args))
    return {"dados": resultados, "total": len(resultados), "sucesso": True}, 200
