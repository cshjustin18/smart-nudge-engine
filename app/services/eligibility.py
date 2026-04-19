from datetime import datetime, time
from typing import Optional


def is_within_peak_window(now_dt: datetime, peak_time: time, minutes: int = 15) -> bool:
    peak_dt = now_dt.replace(
        hour=peak_time.hour,
        minute=peak_time.minute,
        second=0,
        microsecond=0,
    )
    delta_minutes = (peak_dt - now_dt).total_seconds() / 60
    return 0 <= delta_minutes <= minutes


def is_in_dnd(now_t: time, dnd_start: Optional[time], dnd_end: Optional[time]) -> bool:
    if dnd_start is None or dnd_end is None:
        return False

    # 一般區間，例如 13:00~15:00
    if dnd_start < dnd_end:
        return dnd_start <= now_t < dnd_end

    # 跨午夜，例如 20:00~07:00
    return now_t >= dnd_start or now_t < dnd_end