"""Acesso a dados de usuários. A senha nunca é exposta nem comparada em SQL."""
from werkzeug.security import check_password_hash, generate_password_hash

from src.database.connection import get_db

_PUBLIC = "id, nome, email, tipo, criado_em"


def listar():
    return [dict(r) for r in get_db().execute(f"SELECT {_PUBLIC} FROM usuarios").fetchall()]


def buscar_por_id(usuario_id):
    row = get_db().execute(f"SELECT {_PUBLIC} FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return dict(row) if row else None


def criar(nome, email, senha, tipo="cliente"):
    db = get_db()
    cur = db.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, generate_password_hash(senha, method="pbkdf2:sha256"), tipo))
    db.commit()
    return cur.lastrowid


def autenticar(email, senha):
    """Retorna o usuário (sem senha) se as credenciais forem válidas, senão None."""
    row = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    if row and check_password_hash(row["senha"], senha):
        return {"id": row["id"], "nome": row["nome"], "email": row["email"], "tipo": row["tipo"]}
    return None
