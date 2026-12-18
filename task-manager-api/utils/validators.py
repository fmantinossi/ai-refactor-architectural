"""Validações de entrada reutilizadas por POST e PUT (substitui utils/helpers.py)."""
import re
from datetime import datetime

from config.settings import (
    EMAIL_REGEX, MIN_PASSWORD_LENGTH, PRIORITY_MAX, PRIORITY_MIN, TITLE_MAX_LENGTH,
    TITLE_MIN_LENGTH, VALID_ROLES, VALID_STATUSES,
)
from utils.errors import ValidationError


def require_json(data):
    if not data or not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    return data


def validate_title(title):
    if not isinstance(title, str):
        raise ValidationError("Título inválido")
    if len(title) < TITLE_MIN_LENGTH:
        raise ValidationError("Título muito curto")
    if len(title) > TITLE_MAX_LENGTH:
        raise ValidationError("Título muito longo")
    return title


def validate_status(status):
    if status not in VALID_STATUSES:
        raise ValidationError("Status inválido")
    return status


def validate_priority(priority):
    if isinstance(priority, bool) or not isinstance(priority, int):
        raise ValidationError("Prioridade inválida")
    if priority < PRIORITY_MIN or priority > PRIORITY_MAX:
        raise ValidationError("Prioridade deve ser entre 1 e 5")
    return priority


def parse_due_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")


def normalize_tags(tags):
    return ",".join(tags) if isinstance(tags, list) else tags


def validate_email(email):
    if not isinstance(email, str) or not re.match(EMAIL_REGEX, email):
        raise ValidationError("Email inválido")
    return email


def validate_password(password, message="Senha deve ter no mínimo 4 caracteres"):
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(message)
    return password


def validate_role(role):
    if role not in VALID_ROLES:
        raise ValidationError("Role inválido")
    return role


def parse_int_arg(value, name):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"Parâmetro {name} deve ser um inteiro")
