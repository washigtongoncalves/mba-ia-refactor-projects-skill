from datetime import datetime, timezone


def utc_now():
    # Sem fuso de propósito: é o formato já gravado no banco e devolvido pela API.
    return datetime.now(timezone.utc).replace(tzinfo=None)
