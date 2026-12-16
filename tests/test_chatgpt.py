"""ChatGPT Desktop : extraction des reponses, suivi, focus et reponse chargee par appli."""
import pytest

pytest.importorskip("PySide6")

from codex_tts.core.state import STATE  # noqa: E402
from codex_tts.services import claude_desktop as cd  # noqa: E402
from codex_tts.services import foreground  # noqa: E402


# ----------------------------------------------------------------- faux arbre UI Automation
class C:
    def __init__(self, kind, name="", children=(), lct="Texte", cls=""):
        self.ControlTypeName = kind
        self.Name = name
        self._children = list(children)
        self.LocalizedControlType = lct
        self.ClassName = cls

    def GetChildren(self):
        return list(self._children)

    def GetFirstChildControl(self):
        return self._children[0] if self._children else None

    def Exists(self, *_):
        return True


class Win:
    def __init__(self, conv):
        self.conv = conv

    def GroupControl(self, Name=None):
        return self.conv


def T(name, lct="Texte"):
    return C("TextControl", name, lct=lct)


def P(*parts):
    return C("GroupControl", children=[p if isinstance(p, C) else T(p) for p in parts], cls="Paragraph")


def B(name):
    return C("ButtonControl", name)


DONE = [B("Copier"), B("Évaluer la réponse"), B("Lire à voix haute"), B("Partager"), B("Autres actions")]


def turn(question, answer, done=True):
    kids = [T("Vous avez dit :"), C("GroupControl", children=[T(question)]), B("Copier le message")]
    if answer is not None:
        kids += [T("ChatGPT a dit :")] + answer + (DONE if done else [])
    return C("GroupControl", children=kids)


def window(*turns):
    conv = C("GroupControl", "Conversation", children=[
        C("GroupControl", children=[C("StatusBarControl", children=[T("Chargement des messages plus anciens…")]),
                                    C("GroupControl", children=list(turns))]),
    ])
    return Win(conv)


CODE_BLOCK = C("GroupControl", children=[
    C("GroupControl", children=[C("GroupControl", children=[T("powershell")]),
                                B("Activer le retour à la ligne"), B("Copier le code")]),
    C("GroupControl", children=[C("TextControl", "", children=[T("python lancer.py")], lct="code")]),
])
FILE_CARD = C("GroupControl", children=[B("Ouvrir l’aperçu de test.html"), T("test.html"), T("HTML"),
                                        B("Télécharger le fichier")])
CITATION = C("HyperlinkControl", "GitHub: Pixal3D, https://github.com/x/y", children=[T("GitHub")])
LINK = C("HyperlinkControl", "la doc", children=[T("la doc")])


# ------------------------------------------------------------------------ extraction
def test_complete_answer_paragraphs_without_code_label_citations_or_file_card():
    answer = [
        P("J'ai préparé le test ", C("TextControl", "", children=[T("Pixal3D natif")], lct="important"), "."),
        P("Lis ", LINK, " pour la suite."),
        P("Le modèle accepte six vues. ", CITATION),
        T("1. Les solutions", lct="titre"),
        CODE_BLOCK,
        FILE_CARD,
        P("Fin de la réponse."),
    ]
    info = cd._scan_chatgpt(window(turn("Bonjour", [P("Ancienne.")]), turn("Et ensuite ?", answer)))
    assert info["claude"] and info["complete"] and not info["streaming"]
    assert info["total"] == 4
    assert info["paragraphs"] == [
        "J'ai préparé le test Pixal3D natif.",
        "Lis la doc pour la suite.",
        "Le modèle accepte six vues.",
        "1. Les solutions.",
        "Fin de la réponse.",
    ]


def test_streaming_answer_last_paragraph_still_open():
    info = cd._scan_chatgpt(window(turn("Q", [P("Premier paragraphe."), P("Deuxième en cours")], done=False)))
    assert info["claude"] and info["streaming"] and not info["complete"]
    assert info["done_count"] == 1


def test_question_just_sent_is_not_an_answer():
    info = cd._scan_chatgpt(window(turn("Q1", [P("R1.")]), turn("Q2", None)))
    assert info["claude"] is False and info["streaming"] is False and info["total"] == 3


def test_tracker_reads_new_chatgpt_answer_and_partials():
    t = cd.ResponseTracker()
    old = window(turn("Q1", [P("Ancienne réponse.")]))
    assert t.feed(cd._scan_chatgpt(old), "Mon chat") == ("load", "Ancienne réponse.")
    t.feed(cd._scan_chatgpt(window(turn("Q1", [P("Ancienne réponse.")]), turn("Q2", None))), "Mon chat")
    s1 = window(turn("Q1", [P("Ancienne réponse.")]), turn("Q2", [P("Un."), P("Deux")], done=False))
    assert t.feed(cd._scan_chatgpt(s1), "Mon chat") == (None, "")
    assert t.feed(cd._scan_chatgpt(s1), "Mon chat") == ("partial", "Un.")  # stable : envoye
    end = window(turn("Q1", [P("Ancienne réponse.")]), turn("Q2", [P("Un."), P("Deux trois.")]))
    action, text = t.feed(cd._scan_chatgpt(end), "Mon chat")
    assert action == "read" and text == "Un.\n\nDeux trois." and t.remaining == "Deux trois."


def test_both_apps_are_followed():
    assert [a.key for a in cd.CHAT_APPS] == ["claude", "chatgpt"]
    assert cd.APP_LABELS["chatgpt"] == "ChatGPT"


# ---------------------------------------------------------------------- premier plan
def test_chat_app_keys_and_focus():
    assert foreground.chat_app_key("ChatGPT.exe") == "chatgpt"
    assert foreground.chat_app_key("claude.exe") == "claude"
    assert foreground.chat_app_key("notepad.exe") is None
    assert "chatgpt.exe" in foreground.CHAT_APP_EXES


def test_focus_tracker_active_in_chatgpt(monkeypatch):
    monkeypatch.setattr(foreground, "foreground_pid", lambda: 4242)
    monkeypatch.setattr(foreground, "exe_name", lambda pid: "chatgpt.exe")
    assert foreground.FocusTracker(initial=False).update() is True


# ------------------------------------------------------------ reponse chargee par appli
def test_play_reads_the_response_of_the_app_in_front(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    from codex_tts.ui import ui_main
    from codex_tts.ui.app_actions import AppActions

    calls = []
    monkeypatch.setattr(ui_main, "speak_with_ui", lambda app_, text, **kw: calls.append((text, kw.get("origin"))))
    monkeypatch.setattr(STATE.ui, "root", app)
    monkeypatch.setattr(STATE.playback, "busy", False)
    monkeypatch.setattr(STATE.playback, "paused", False)
    front = {"exe": "chatgpt.exe"}
    monkeypatch.setattr(foreground, "foreground_pid", lambda: 77)
    monkeypatch.setattr(foreground, "exe_name", lambda pid: front["exe"])

    acts = AppActions()
    acts.set_loaded_text("Réponse de Claude.", source="claude")
    acts.set_loaded_text("Réponse de ChatGPT.", source="chatgpt")
    acts.play_last()
    assert calls[-1] == ("Réponse de ChatGPT.", "chatgpt")
    front["exe"] = "claude.exe"
    acts.play_last()
    assert calls[-1] == ("Réponse de Claude.", "claude")
    # Ailleurs : la derniere appli qui a charge une reponse
    front["exe"] = "notepad.exe"
    assert acts.loaded_text() == "Réponse de ChatGPT."


def test_selection_ignored_when_chatgpt_in_front(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    from codex_tts.ui.app_actions import AppActions

    class FakeWatcher:
        enabled = True
        has_selection = True
        available = True

        def set_enabled(self, v):
            self.enabled = v

    acts = AppActions()
    acts.selection = FakeWatcher()
    monkeypatch.setattr(foreground, "foreground_pid", lambda: 11)
    monkeypatch.setattr(foreground, "exe_name", lambda pid: "chatgpt.exe")
    assert acts.selection_active() is False
