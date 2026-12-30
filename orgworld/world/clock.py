from __future__ import annotations

from datetime import datetime, timedelta, timezone


def parse_iso(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def format_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Clock:

    def __init__(self, calendar_start: str, saved: dict | None = None):
        self.start = parse_iso(calendar_start)
        saved = saved or {}
        real_origin = saved.get("real_origin")
        self.real_origin = parse_iso(real_origin) if real_origin else datetime.now(timezone.utc)
        self.advanced_seconds = float(saved.get("advanced_seconds", 0.0))

    def to_state(self) -> dict:
        return {
            "real_origin": format_iso(self.real_origin),
            "advanced_seconds": self.advanced_seconds,
            "now": self.now(),
        }

    def exclude(self, seconds: float) -> None:
        self.real_origin = self.real_origin + timedelta(seconds=max(0.0, float(seconds)))

    frozen_real = None

    def now_dt(self) -> datetime:
        real_now = self.frozen_real or datetime.now(timezone.utc)
        real_elapsed = (real_now - self.real_origin).total_seconds()
        return self.start + timedelta(seconds=real_elapsed + self.advanced_seconds)

    def now(self) -> str:
        return format_iso(self.now_dt())

    def advance(self, minutes: int, earliest_pending: str | None) -> dict:
        if minutes <= 0:
            raise ValueError("minutes must be > 0")
        cur = self.now_dt()
        requested_until = cur + timedelta(minutes=minutes)
        target = requested_until
        stopped_early = False
        if earliest_pending:
            t = parse_iso(earliest_pending)
            if cur <= t <= requested_until:
                target = max(t, cur)
                stopped_early = True
        delta = (target - cur).total_seconds()
        if delta > 0:
            self.advanced_seconds += delta
        return {
            "now": format_iso(target),
            "requested_until": format_iso(requested_until),
            "stopped_early": stopped_early,
        }
