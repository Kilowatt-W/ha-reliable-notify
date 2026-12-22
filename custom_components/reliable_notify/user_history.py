"""Per-user notification history (3.11.0).

Every Home Assistant user sees the notifications that reached their own devices:
Companion apps registered with their HA login, Reliable Notify targets on those
apps, people linked to their user and destinations an administrator assigned.
The filter runs on the server, a user never receives other people's messages.
"""
from __future__ import annotations

import re

# Page in HA that shows "my notifications"; also the default tap target.
HISTORY_PATH = "/reliable-notify-history"
DEFAULT_USER_HISTORY = {"sidebar": False, "users": {}}
MAX_EXTRA = 50
_NAME = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)?$")
_USER_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_SLUG = re.compile(r"[^a-z0-9]+")
_UMLAUTS = str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "ss"})


def validate_user_history(value):
    """{"sidebar": bool, "users": {user_id: [destination, ...]}} (raises ValueError)."""
    if value is None:
        value = {}
    if not isinstance(value, dict) or set(value) - set(DEFAULT_USER_HISTORY):
        raise ValueError("user_history must be an object with sidebar and users")
    result = {**DEFAULT_USER_HISTORY, **value}
    if type(result["sidebar"]) is not bool:
        raise ValueError("sidebar must be true or false")
    users = result["users"]
    if not isinstance(users, dict) or len(users) > 200:
        raise ValueError("users must be an object")
    clean = {}
    for user_id, extra in users.items():
        if not isinstance(user_id, str) or not _USER_ID.fullmatch(user_id):
            raise ValueError("invalid user id")
        if not isinstance(extra, list) or len(extra) > MAX_EXTRA:
            raise ValueError(f"at most {MAX_EXTRA} destinations per user")
        names = []
        for item in extra:
            if not isinstance(item, str) or not _NAME.fullmatch(item.strip().lower()):
                raise ValueError("destinations are target names or entity/action ids")
            item = item.strip().lower()
            if item not in names:
                names.append(item)
        if names:
            clean[user_id] = names
    return {"sidebar": result["sidebar"], "users": clean}


def validate_archive_url(value):
    """Tap target of Companion notifications: empty, a path in HA or an http(s) address."""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("archive_url must be text")
    value = value.strip()
    if not value:
        return ""
    if len(value) > 500 or any(char.isspace() for char in value):
        raise ValueError("archive_url must be one address without spaces")
    if value.startswith("/") and not value.startswith("//"):
        return value
    if re.match(r"^https?://[^/\s]+", value, re.I):
        return value
    raise ValueError("archive_url must start with / or http(s)://")


def mobile_service(device_name):
    """notify service of a Companion app: like HA's slugify for the usual device names."""
    try:
        from homeassistant.util import slugify
        return "notify.mobile_app_" + slugify(device_name)
    except ImportError:  # unit tests without Home Assistant
        text = str(device_name).lower().translate(_UMLAUTS)
        return "notify.mobile_app_" + _SLUG.sub("_", text).strip("_")


def user_destinations(user_id, routes, settings, mobile_apps, person_users):
    """(actions, targets) that belong to ``user_id``.

    ``mobile_apps``: [(user_id, device_name)] of the Companion app config entries;
    ``person_users``: {person entity: user_id}. Actions match archive actions and
    direct notify services, targets match archive targets and notify entities.
    """
    recipients = (routes or {}).get("recipients") or {}
    actions, targets = set(), set()
    for owner, device in mobile_apps:
        if owner == user_id and device:
            actions.add(mobile_service(device))
    for name, spec in recipients.items():
        if isinstance(spec, dict) and spec.get("action") in actions:
            targets.add(name)
    for name, spec in ((routes or {}).get("persons") or {}).items():
        if isinstance(spec, dict) and person_users.get(spec.get("entity")) == user_id:
            targets.update(name for name in (spec.get("channels") or {}).values() if isinstance(name, str))
    targets.update((settings or {}).get("users", {}).get(user_id, []))
    # A target also matches direct calls to its device or notify entity.
    for name in list(targets):
        spec = recipients.get(name)
        if not isinstance(spec, dict):
            continue
        action = spec.get("action") or ""
        if action.startswith("notify.mobile_app_"):
            actions.add(action)
        if spec.get("target_entity"):
            targets.add(spec["target_entity"])
    return actions, targets
