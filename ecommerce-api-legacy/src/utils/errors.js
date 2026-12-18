// Exceções de domínio convertidas em respostas HTTP pelo error handler.
class AppError extends Error {
  constructor(message, status = 500) {
    super(message);
    this.status = status;
  }
}
class ValidationError extends AppError { constructor(m) { super(m, 400); } }
class AuthenticationError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }

module.exports = { AppError, ValidationError, AuthenticationError, ForbiddenError, NotFoundError };
