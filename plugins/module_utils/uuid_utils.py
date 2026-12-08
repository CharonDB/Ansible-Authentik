import uuid


def ensure_uuid(value):
    """Convert string to UUID if needed, return None if value is None."""
    if value is None:
        return None
    if isinstance(value, str):
        return uuid.UUID(value)
    return value


def ensure_uuid_list(values):
    """Convert list of strings to UUID objects, return None if list is None."""
    if values is None:
        return None
    return [uuid.UUID(v) if isinstance(v, str) else v for v in values]
