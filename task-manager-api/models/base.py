"""Persistência comum aos models: commit/rollback em um único lugar."""
import logging

from sqlalchemy.exc import SQLAlchemyError

from database import db
from utils.errors import AppError

logger = logging.getLogger(__name__)


class CRUDMixin:
    def save(self, error_message="Erro ao salvar"):
        try:
            db.session.add(self)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            logger.exception(error_message)
            raise AppError(error_message, 500)
        return self

    def remove(self, error_message="Erro ao deletar"):
        try:
            db.session.delete(self)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            logger.exception(error_message)
            raise AppError(error_message, 500)


def commit_or_fail(error_message):
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        logger.exception(error_message)
        raise AppError(error_message, 500)
