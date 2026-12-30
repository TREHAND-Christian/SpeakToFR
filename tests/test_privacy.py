from types import SimpleNamespace

import pytest

from codex_tts.core import privacy


@pytest.fixture
def installed(tmp_path, monkeypatch):
    state = {}
    monkeypatch.setattr(privacy, "sys", SimpleNamespace(
        frozen=True, executable=str(tmp_path / "SpeakToFR.exe")))
    monkeypatch.setattr(privacy, "load_prefs", lambda: state)
    monkeypatch.setattr(privacy, "save_prefs", state.update)
    return tmp_path / "privacy.ini"


@pytest.mark.parametrize("translation,remote", [(0, 0), (1, 0), (0, 1), (1, 1)])
def test_install_and_reinstall(installed, translation, remote):
    def install(stamp):
        installed.write_text(
            f"[privacy]\ninstallation={stamp}\ntranslation={translation}\nremote={remote}\n",
            encoding="ascii")
    install("one")
    assert privacy.network_choices() == (bool(translation), bool(remote))
    privacy.set_network_choices(not translation, not remote)
    assert privacy.network_choices() == (not translation, not remote)
    install("two")
    assert privacy.network_choices() == (bool(translation), bool(remote))


def test_absent_or_incomplete_settings(installed):
    assert privacy.network_choices() == (False, False)
    installed.write_text("[privacy]\ninstallation=one\ntranslation=1\n")
    assert privacy.network_choices() == (False, False)


def test_source_and_invalid_prefs(monkeypatch):
    monkeypatch.setattr(privacy, "sys", SimpleNamespace())
    monkeypatch.setattr(privacy, "load_prefs", lambda: {
        "network": {"installation": "source", "translation": "false", "remote": 1}})
    assert privacy.network_choices() == (False, False)
