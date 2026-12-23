from datetime import datetime
from zoneinfo import ZoneInfo

CAMPUS_TZ = ZoneInfo("Asia/Baku")


def get_now() -> datetime:
    """Current campus time. Tests replace this dependency with a fixed time."""
    return datetime.now(CAMPUS_TZ)
