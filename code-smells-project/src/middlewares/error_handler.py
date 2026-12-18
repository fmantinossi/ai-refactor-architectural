"""Tratamento de erros centralizado: exceções de domínio -> JSON; inesperados -> 500 genérico."""
from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.utils.errors import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        body = {"erro": err.message}
        if err.sucesso is not None:
            body["sucesso"] = err.sucesso
        return jsonify(body), err.status

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({"erro": err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        app.logger.exception("Erro não tratado: %s", err)  # detalhe só no log
        return jsonify({"erro": "Erro interno do servidor"}), 500
