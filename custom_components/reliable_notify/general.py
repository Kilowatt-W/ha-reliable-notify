"""General operating options as edited in the admin panel (3.11.0)."""
from __future__ import annotations

import re

from .routing import is_own_entity
from .smart import parse_clock

GENERAL_DEFAULTS = {
    "target_entity": "", "retry_interval": 30, "dead_letter_days": 30, "legacy_notify_services": True,
    "companion_grouping": True, "incident_admin_only": False, "incident_mirror": "none",
    "daily_report_recipient": "", "daily_report_time": "08:00",
}
_REPORT_RECIPIENT = re.compile(r"[a-z][a-z0-9_]{0,63}")


def general_settings(settings):
    return {key: default if settings.get(key) is None else settings[key]
            for key, default in GENERAL_DEFAULTS.items()}


def validate_general(value, own_entities=()):
    """General operating options (same rules as the HA options dialog); raises ValueError."""
    if not isinstance(value, dict) or set(value) - set(GENERAL_DEFAULTS):
        raise ValueError("unknown general setting")
    result = {}
    for key, raw in value.items():
        default = GENERAL_DEFAULTS[key]
        if isinstance(default, bool):
            if type(raw) is not bool:
                raise ValueError(f"{key} must be true or false")
        elif isinstance(default, int):
            limits = {"retry_interval": (10, 3600), "dead_letter_days": (1, 365)}[key]
            if type(raw) is not int or not limits[0] <= raw <= limits[1]:
                raise ValueError(f"{key} must be {limits[0]}..{limits[1]}")
        elif key == "incident_mirror":
            if raw not in ("none", "persistent_notification", "repairs"):
                raise ValueError("invalid incident_mirror")
        else:
            if not isinstance(raw, str):
                raise ValueError(f"{key} must be text")
            raw = raw.strip()
            if key == "daily_report_time":
                parse_clock(raw)
            elif key == "daily_report_recipient" and raw and not _REPORT_RECIPIENT.fullmatch(raw):
                raise ValueError("invalid report recipient")
            elif key == "target_entity" and raw:
                if not raw.startswith("notify.") or is_own_entity(raw, own_entities):
                    raise ValueError("default target must be a notify entity of a device")
        result[key] = raw
    return result
