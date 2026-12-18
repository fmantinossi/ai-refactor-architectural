"""Datas em UTC naive (compatíveis com os valores já gravados no banco)."""
from datetime import datetime, timezone


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)
