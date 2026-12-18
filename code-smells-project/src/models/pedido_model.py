"""Acesso a dados de pedidos e itens. Criação em uma única transação."""
from src.database.connection import get_db

_SELECT_PEDIDOS = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.produto_id, i.quantidade, i.preco_unitario,
           COALESCE(pr.nome, 'Desconhecido') AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
"""


def listar(usuario_id=None):
    """Lista pedidos com itens em uma única query (sem N+1)."""
    sql, params = _SELECT_PEDIDOS, ()
    if usuario_id is not None:
        sql += " WHERE p.usuario_id = ?"
        params = (usuario_id,)
    rows = get_db().execute(sql + " ORDER BY p.id, i.id", params).fetchall()

    pedidos = {}
    for r in rows:
        pedido = pedidos.setdefault(r["id"], {
            "id": r["id"], "usuario_id": r["usuario_id"], "status": r["status"],
            "total": r["total"], "criado_em": r["criado_em"], "itens": []})
        if r["produto_id"] is not None:
            pedido["itens"].append({
                "produto_id": r["produto_id"], "produto_nome": r["produto_nome"],
                "quantidade": r["quantidade"], "preco_unitario": r["preco_unitario"]})
    return list(pedidos.values())


def criar(usuario_id, itens_precificados, total):
    """Cria pedido + itens + baixa de estoque atomicamente.

    itens_precificados: lista de dicts {produto_id, quantidade, preco_unitario}.
    """
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total))
        pedido_id = cur.lastrowid
        for item in itens_precificados:
            db.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                "VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], item["preco_unitario"]))
            db.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                       (item["quantidade"], item["produto_id"]))
        db.commit()
        return pedido_id
    except Exception:
        db.rollback()
        raise


def atualizar_status(pedido_id, status):
    db = get_db()
    db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))
    db.commit()
