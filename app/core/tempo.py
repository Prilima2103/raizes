from datetime import datetime, timezone


def agora() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def iso(valor: datetime | None) -> str | None:
    if valor is None:
        return None
    return valor.isoformat() + "Z"
