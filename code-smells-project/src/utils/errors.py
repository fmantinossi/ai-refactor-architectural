"""Exceções de domínio convertidas em respostas HTTP pelo error handler central."""


class AppError(Exception):
    status = 500

    def __init__(self, message, sucesso=None):
        super().__init__(message)
        self.message = message
        self.sucesso = sucesso  # quando não-None, entra no payload de erro


class ValidationError(AppError):
    status = 400


class AuthenticationError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404
