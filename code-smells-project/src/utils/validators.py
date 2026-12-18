"""Validações de entrada reutilizadas por POST e PUT."""
from src.config.settings import (
    CATEGORIAS_VALIDAS, NOME_PRODUTO_MAX, NOME_PRODUTO_MIN, STATUS_PEDIDO_VALIDOS,
)
from src.utils.errors import ValidationError


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def require_json(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    return dados


def validate_produto(dados):
    """Valida e normaliza o payload de produto (criação e atualização)."""
    require_json(dados)
    for campo, msg in (("nome", "Nome é obrigatório"),
                       ("preco", "Preço é obrigatório"),
                       ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise ValidationError(msg)

    nome, preco, estoque = dados["nome"], dados["preco"], dados["estoque"]
    categoria = dados.get("categoria", "geral")

    if not _is_number(preco):
        raise ValidationError("Preço inválido")
    if not _is_number(estoque):
        raise ValidationError("Estoque inválido")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if not isinstance(nome, str):
        raise ValidationError("Nome inválido")
    if len(nome) < NOME_PRODUTO_MIN:
        raise ValidationError("Nome muito curto")
    if len(nome) > NOME_PRODUTO_MAX:
        raise ValidationError("Nome muito longo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(list(CATEGORIAS_VALIDAS)))

    return {"nome": nome, "descricao": dados.get("descricao", ""), "preco": preco,
            "estoque": estoque, "categoria": categoria}


def validate_usuario(dados):
    require_json(dados)
    nome, email, senha = dados.get("nome", ""), dados.get("email", ""), dados.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    return nome, email, senha


def validate_login(dados):
    dados = dados if isinstance(dados, dict) else {}
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def validate_pedido(dados):
    require_json(dados)
    usuario_id, itens = dados.get("usuario_id"), dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens or not isinstance(itens, list):
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    for item in itens:
        if (not isinstance(item, dict) or "produto_id" not in item
                or not isinstance(item.get("quantidade"), int) or item["quantidade"] <= 0):
            raise ValidationError("Item inválido: informe produto_id e quantidade positiva")
    return usuario_id, itens


def validate_status_pedido(dados):
    dados = dados if isinstance(dados, dict) else {}
    status = dados.get("status", "")
    if status not in STATUS_PEDIDO_VALIDOS:
        raise ValidationError("Status inválido")
    return status


def parse_busca(args):
    """Extrai filtros da query string de busca de produtos."""
    try:
        preco_min = float(args["preco_min"]) if args.get("preco_min") else None
        preco_max = float(args["preco_max"]) if args.get("preco_max") else None
    except ValueError:
        raise ValidationError("preco_min/preco_max devem ser numéricos")
    return args.get("q", ""), args.get("categoria"), preco_min, preco_max
