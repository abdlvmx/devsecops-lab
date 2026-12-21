from datetime import datetime, timedelta
from typing import Iterable, Optional


def security_status(
    now: datetime,
    security_times: Iterable[datetime],
    heartbeat: Optional[datetime] = None,
) -> str:
    """Проверить события Windows Security и последний heartbeat одного хоста в UTC."""
    last_security = max((ts for ts in security_times if ts <= now), default=None)
    if last_security is not None and now - last_security < timedelta(minutes=20):
        return "пробела нет"
    if heartbeat is not None and timedelta(0) <= now - heartbeat <= timedelta(minutes=5):
        return "пробел в Security"
    return "недостаточно данных"
