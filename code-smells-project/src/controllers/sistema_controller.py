"""Relatório de vendas, health check e operações administrativas."""
from src.config.settings import DESCONTO_FAIXAS, Settings
from src.models import relatorio_model


def calcular_desconto(faturamento):
    return next((faturamento * taxa for minimo, taxa in DESCONTO_FAIXAS if faturamento > minimo), 0)


def relatorio_vendas():
    total_pedidos, faturamento, por_status = relatorio_model.totais_vendas()
    desconto = calcular_desconto(faturamento)
    return {"dados": {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status.get("pendente", 0),
        "pedidos_aprovados": por_status.get("aprovado", 0),
        "pedidos_cancelados": por_status.get("cancelado", 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }, "sucesso": True}, 200


def health():
    return {"status": "ok", "database": "connected",
            "counts": relatorio_model.contagens(), "versao": Settings.VERSION}, 200


def index():
    return {"mensagem": "Bem-vindo à API da Loja", "versao": Settings.VERSION, "endpoints": {
        "produtos": "/produtos", "usuarios": "/usuarios", "pedidos": "/pedidos",
        "login": "/login", "relatorios": "/relatorios/vendas", "health": "/health"}}, 200


def reset_database():
    relatorio_model.apagar_tudo()
    return {"mensagem": "Banco de dados resetado", "sucesso": True}, 200
