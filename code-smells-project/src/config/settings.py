"""Configuração central da aplicação. Valores sensíveis vêm de variáveis de ambiente."""
import os


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    # Rotas /admin/* só funcionam quando um token é configurado.
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    VERSION = "1.0.0"


# Constantes de negócio
CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
STATUS_PEDIDO_VALIDOS = ("pendente", "aprovado", "enviado", "entregue", "cancelado")
NOME_PRODUTO_MIN = 2
NOME_PRODUTO_MAX = 200
# (faturamento mínimo exclusivo, percentual de desconto), do maior para o menor
DESCONTO_FAIXAS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
