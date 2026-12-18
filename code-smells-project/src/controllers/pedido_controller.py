"""Fluxo e regras de pedidos: precificação, validação de estoque e notificações."""
from src.models import pedido_model, produto_model
from src.services import notification_service
from src.utils.errors import ValidationError
from src.utils.validators import validate_pedido, validate_status_pedido


def criar(dados):
    usuario_id, itens = validate_pedido(dados)

    total, precificados = 0, []
    for item in itens:
        produto = produto_model.buscar_por_id(item["produto_id"])
        if produto is None:
            raise ValidationError(f"Produto {item['produto_id']} não encontrado", sucesso=False)
        if produto["estoque"] < item["quantidade"]:
            raise ValidationError(f"Estoque insuficiente para {produto['nome']}", sucesso=False)
        total += produto["preco"] * item["quantidade"]
        precificados.append({"produto_id": produto["id"], "quantidade": item["quantidade"],
                             "preco_unitario": produto["preco"]})

    pedido_id = pedido_model.criar(usuario_id, precificados, total)
    notification_service.pedido_criado(pedido_id, usuario_id)
    return {"dados": {"pedido_id": pedido_id, "total": total}, "sucesso": True,
            "mensagem": "Pedido criado com sucesso"}, 201


def listar_por_usuario(usuario_id):
    return {"dados": pedido_model.listar(usuario_id), "sucesso": True}, 200


def listar_todos():
    return {"dados": pedido_model.listar(), "sucesso": True}, 200


def atualizar_status(pedido_id, dados):
    status = validate_status_pedido(dados)
    pedido_model.atualizar_status(pedido_id, status)
    notification_service.status_alterado(pedido_id, status)
    return {"sucesso": True, "mensagem": "Status atualizado"}, 200
