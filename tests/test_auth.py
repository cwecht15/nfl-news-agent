"""dashboard.auth — the remember-this-device token behind the password gate."""

import pytest

from dashboard import auth

NOW = 1_800_000_000
DAY = 86400


def test_round_trip_and_expiry():
    token = auth.make_token("pw", now=NOW, days=90)
    assert auth.token_expiry(token) == NOW + 90 * DAY
    assert auth.verify_token(token, "pw", now=NOW)
    assert auth.verify_token(token, "pw", now=NOW + 90 * DAY - 1)
    assert not auth.verify_token(token, "pw", now=NOW + 90 * DAY)


def test_changing_the_password_invalidates_the_token():
    assert not auth.verify_token(auth.make_token("old", now=NOW), "new", now=NOW)


def test_tampering_is_rejected():
    expiry, signature = auth.make_token("pw", now=NOW).split(".")
    flipped = ("0" if signature[0] != "0" else "1") + signature[1:]
    assert not auth.verify_token(f"{expiry}.{flipped}", "pw", now=NOW)
    assert not auth.verify_token(f"{int(expiry) + DAY}.{signature}", "pw", now=NOW)


@pytest.mark.parametrize(
    "token", [None, "", "abc", "x.y", ".", "1.2.3", f"{NOW + DAY}.", f"{NOW + DAY}.é", "9" * 5000 + ".a"]
)
def test_malformed_tokens_are_rejected_without_raising(token):
    assert auth.verify_token(token, "pw", now=NOW) is False


def test_non_ascii_password():
    assert auth.verify_token(auth.make_token("pässwörd", now=NOW), "pässwörd", now=NOW)


# --- the gate itself, with Streamlit's own test runner ---

def _app():
    from dashboard.auth import is_authenticated, require_password
    import streamlit as st

    is_authenticated()
    require_password(entrypoint=True)
    require_password()  # the page's own call
    st.write("inside")


@pytest.fixture
def run_gate(monkeypatch):
    from streamlit.testing.v1 import AppTest

    emitted = []

    def emit(token, max_age):
        emitted.append((token, max_age))
        return run.confirms

    def run(cookie=None, password="pw", browser_cookie="none", **secrets):
        monkeypatch.setattr(auth, "_read_cookie", lambda: cookie)
        monkeypatch.setattr(auth, "_browser_cookie", lambda: browser_cookie)
        monkeypatch.setattr(auth, "_emit_cookie", emit)
        app = AppTest.from_function(_app)
        app.secrets["dashboard_password"] = password
        for key, value in secrets.items():
            app.secrets[key] = value
        return app.run()

    run.emitted = emitted
    run.confirms = True  # the browser acknowledges the write
    return run


def _inside(app):
    assert not app.exception
    return any(m.value == "inside" for m in app.markdown)


def test_login_sets_the_cookie_once(run_gate):
    app = run_gate()
    assert not _inside(app)
    app.text_input[0].input("wrong")
    app.button[0].click().run()
    assert not _inside(app) and not run_gate.emitted
    app.text_input[0].input("pw")
    app.button[0].click().run()
    assert _inside(app)
    assert len(run_gate.emitted) == 1
    token, max_age = run_gate.emitted[0]
    assert auth.verify_token(token, "pw") and max_age == 90 * DAY


def test_valid_cookie_skips_the_form_and_is_renewed(run_gate):
    app = run_gate(cookie=auth.make_token("pw"))
    assert _inside(app)
    assert _inside(app.run())  # later reruns do not write it again
    assert len(run_gate.emitted) == 1


def test_cookie_from_an_old_password_shows_the_form(run_gate):
    assert not _inside(run_gate(cookie=auth.make_token("old")))


def test_remember_days_zero_turns_the_cookie_off(run_gate):
    app = run_gate(cookie=auth.make_token("pw"), remember_days=0)
    assert not _inside(app) and not app.caption
    app.text_input[0].input("pw")
    app.button[0].click().run()
    assert _inside(app) and not run_gate.emitted


def test_cookie_only_the_browser_can_see_signs_in(run_gate):
    """Streamlit Cloud strips cookies from the handshake: the header read is empty."""
    app = run_gate(browser_cookie=auth.make_token("pw"))
    assert _inside(app)
    assert len(run_gate.emitted) == 1  # renewed


def test_bad_browser_cookie_shows_the_form(run_gate):
    assert not _inside(run_gate(browser_cookie=auth.make_token("old")))
    assert not _inside(run_gate(browser_cookie="garbage"))


def test_write_is_repeated_until_the_browser_confirms(run_gate):
    run_gate.confirms = False
    app = run_gate(cookie=auth.make_token("pw"))
    app.run()
    assert len(run_gate.emitted) == 2
    assert run_gate.emitted[0] == run_gate.emitted[1]  # same token, not a new one per run
    run_gate.confirms = True
    app.run()
    app.run()
    assert len(run_gate.emitted) == 3


def test_form_waits_for_the_browser_but_never_locks_anyone_out(run_gate):
    app = run_gate(browser_cookie=None)  # the frame has not answered (or never will)
    assert not _inside(app) and not app.text_input
    app.button[0].click().run()
    assert app.text_input
    app.text_input[0].input("pw")
    app.button[0].click().run()
    assert _inside(app)
