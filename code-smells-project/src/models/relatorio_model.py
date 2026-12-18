"""Consultas agregadas (relatório de vendas e contagens para health check)."""
from src.database.connection import get_db


def totais_vendas():
    """Retorna (total_pedidos, faturamento, contagem_por_status) em 2 queries."""
    db = get_db()
    total, faturamento = db.execute("SELECT COUNT(*), SUM(total) FROM pedidos").fetchone()
    por_status = {r["status"]: r["qtd"] for r in db.execute(
        "SELECT status, COUNT(*) AS qtd FROM pedidos GROUP BY status").fetchall()}
    return total, faturamento or 0, por_status


def contagens():
    db = get_db()
    return {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("produtos", "usuarios", "pedidos")}


def apagar_tudo():
    db = get_db()
    for tabela in ("itens_pedido", "pedidos", "produtos", "usuarios"):
        db.execute(f"DELETE FROM {tabela}")
    db.commit()
