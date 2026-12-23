"""Configuração central. Segredos e ambiente vêm de variáveis de ambiente."""
import os
import secrets


class Settings:
    # Assina os tokens. Sem a variável, é aleatória e os tokens expiram no restart.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
    TOKEN_MAX_AGE_SECONDS = int(os.environ.get("TOKEN_MAX_AGE_SECONDS", str(8 * 3600)))

    # SMTP opcional: sem SMTP_HOST as notificações são apenas registradas em log.
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")


# Constantes de negócio
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")
CLOSED_STATUSES = ("done", "cancelled")
VALID_ROLES = ("user", "admin", "manager")
DEFAULT_ROLE = "user"
ADMIN_ROLE = "admin"
DEFAULT_STATUS = "pending"
DEFAULT_PRIORITY = 3
PRIORITY_MIN, PRIORITY_MAX = 1, 5
HIGH_PRIORITY_MAX = 2
TITLE_MIN_LENGTH, TITLE_MAX_LENGTH = 3, 200
MIN_PASSWORD_LENGTH = 4
DEFAULT_COLOR = "#000000"
RECENT_DAYS = 7
PASSWORD_HASH_METHOD = "pbkdf2:sha256"  # portátil (scrypt exige hashlib.scrypt)
EMAIL_REGEX = r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$"
