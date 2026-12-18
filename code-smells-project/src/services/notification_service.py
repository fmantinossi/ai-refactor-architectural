"""Notificações (e-mail/SMS/push). Hoje apenas registradas em log; ponto único para integração real."""
import logging

logger = logging.getLogger(__name__)


def pedido_criado(pedido_id, usuario_id):
    logger.info("Pedido %s criado para usuario %s (e-mail/SMS/push)", pedido_id, usuario_id)


def status_alterado(pedido_id, status):
    if status == "aprovado":
        logger.info("Pedido %s aprovado. Preparar envio.", pedido_id)
    elif status == "cancelado":
        logger.info("Pedido %s cancelado. Devolver estoque.", pedido_id)
