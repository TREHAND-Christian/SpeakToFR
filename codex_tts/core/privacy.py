"""Installation defaults and per-user choices, renewed on each installation."""
import configparser
import sys
from pathlib import Path

from .prefs import load_prefs, save_prefs


def _defaults():
    if not getattr(sys, "frozen", False):
        return "source", False, False
    config = configparser.ConfigParser(interpolation=None)
    try:
        raw = Path(sys.executable).with_name("privacy.ini").read_bytes()
        config.read_string(raw.decode("utf-16" if raw.startswith(b"\xff\xfe") else "utf-8-sig"))
        section = config["privacy"]
        return (section["installation"], config.getboolean("privacy", "translation"),
                config.getboolean("privacy", "remote"))
    except (KeyError, ValueError, OSError, configparser.Error):
        return "portable", False, False


def network_choices():
    installation, translation, remote = _defaults()
    settings = (load_prefs() or {}).get("network")
    if isinstance(settings, dict) and settings.get("installation") == installation:
        return settings.get("translation") is True, settings.get("remote") is True
    return translation, remote


def set_network_choices(translation, remote):
    save_prefs({"network": {"installation": _defaults()[0],
                            "translation": bool(translation), "remote": bool(remote)}})


def translation_allowed():
    return network_choices()[0]


def remote_allowed():
    return network_choices()[1]
