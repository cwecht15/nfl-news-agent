"""Shared password gate for the dashboard.

`dashboard/app.py` calls `require_password()` before `st.navigation` runs
the selected page, so every page is gated by the entrypoint. The pages in
`dashboard/views/` still call it right after `st.set_page_config()` as a
belt-and-braces measure (it is a no-op once the session is authenticated).

The gate reads `dashboard_password` from `st.secrets`. If no password is
configured (e.g. local dev with no `.streamlit/secrets.toml`), access is
allowed — Streamlit Cloud deploys MUST set the secret to enforce auth.

`st.session_state` dies with the websocket session (reload, phone tab asleep,
redeploy), so a correct password also sets a "remember this device" cookie,
`nfl_agent_auth`, holding `<expiry>.<hmac>`. The HMAC key is the password, so
changing `dashboard_password` signs every device out. Lifetime is the optional
`remember_days` secret (default 90; 0 turns the cookie off).

The cookie is written AND read in the browser, by the tiny component in
`dashboard/auth_cookie/`. Reading it from the request (`st.context.cookies`)
works locally but not on Streamlit Community Cloud, whose proxy strips cookies
from the websocket handshake — the first version of this relied on it and
remembered nobody. The header read is kept only as a fast path that skips the
login form's brief flash on hosts that do forward cookies.
"""

import hashlib
import hmac
import logging
import time
from pathlib import Path

import streamlit as st

logger = logging.getLogger(__name__)

COOKIE_NAME = "nfl_agent_auth"
REMEMBER_DAYS = 90
_DAY = 86400
_PENDING = "_auth_cookie_pending"
_SHOW_FORM = "_auth_show_form"


# --- token (pure) ---------------------------------------------------------

def _sign(expiry: int, password: str) -> str:
    message = f"nfl-news-agent-auth|{expiry}"
    return hmac.new(password.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()


def make_token(password: str, now: float | None = None, days: int = REMEMBER_DAYS) -> str:
    expiry = int((time.time() if now is None else now) + days * _DAY)
    return f"{expiry}.{_sign(expiry, password)}"


def token_expiry(token: str | None) -> int | None:
    """The expiry a token claims (unverified), or None when malformed."""
    try:
        expiry, signature = token.split(".")
        return int(expiry) if signature else None
    except (AttributeError, ValueError):
        return None


def verify_token(token: str | None, password: str, now: float | None = None) -> bool:
    """True for an unexpired token signed with this password. Never raises."""
    expiry = token_expiry(token)
    if expiry is None or expiry <= (time.time() if now is None else now):
        return False
    return _same(token.split(".")[1], _sign(expiry, password))


def _same(a: str, b: str) -> bool:
    # Bytes, because compare_digest rejects non-ASCII str.
    return hmac.compare_digest(a.encode("utf-8", "replace"), b.encode("utf-8", "replace"))


# --- secrets and cookie ---------------------------------------------------

def _expected_password() -> str | None:
    try:
        expected = st.secrets["dashboard_password"]
    except (KeyError, FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        return None
    return expected or None


def _remember_days() -> int:
    try:
        return max(0, int(st.secrets["remember_days"]))
    except Exception:  # unset or not a number
        return REMEMBER_DAYS


def _read_cookie() -> str | None:
    try:
        return st.context.cookies.get(COOKIE_NAME)
    except Exception:  # old Streamlit, or no script context
        return None


_component = None


def _cookie_io(**kwargs):
    """Render the cookie component; returns what the browser reported, or None."""
    global _component
    try:
        if _component is None:
            import streamlit.components.v1 as components
            _component = components.declare_component(
                "nfl_agent_auth_cookie", path=str(Path(__file__).parent / "auth_cookie"))
        return _component(name=COOKIE_NAME, default=None, **kwargs)
    except Exception:  # a failure only costs the remembering
        logger.warning("Remember-device cookie component failed", exc_info=True)
        return None


def _browser_cookie() -> str | None:
    """The cookie as the browser sees it ("none" when it has none); None
    until its frame has answered."""
    return _cookie_io(key="_auth_cookie_read")


def _emit_cookie(token: str, max_age: int) -> bool:
    """Have the browser store the cookie. True once it confirms it did."""
    return _cookie_io(token=token, max_age=max_age, key="_auth_cookie_write") == f"set:{token}"


def _session_ok(password: str) -> bool:
    """This session is signed in, by password earlier or by the cookie now."""
    if st.session_state.get("authenticated"):
        return True
    if not _remember_days() or not verify_token(_read_cookie(), password):
        return False
    st.session_state.authenticated = True
    # Renew on every new session, not just near expiry: Safari (every iPhone
    # browser) drops script-set cookies 7 days after they were last written.
    st.session_state[_PENDING] = True
    return True


# --- gate -----------------------------------------------------------------

def is_authenticated() -> bool:
    """True when no password is configured or this device is signed in."""
    expected = _expected_password()
    return expected is None or _session_ok(expected)


def require_password(entrypoint: bool = False) -> None:
    """Gate the run. Only the entrypoint's call writes the cookie: the pages
    call this again in the same run, and a component key renders once."""
    expected = _expected_password()
    if expected is None:
        return

    days = _remember_days()
    if _session_ok(expected):
        # Written on the runs after the login (a frame sent just before
        # st.rerun() never loads), and re-sent until the browser confirms:
        # a quick click can rerun the page before the frame has loaded.
        token = st.session_state.get(_PENDING)
        if token and days and entrypoint:
            if token is True:
                token = st.session_state[_PENDING] = make_token(expected, days=days)
            if _emit_cookie(token, days * _DAY):
                del st.session_state[_PENDING]
        return

    st.title("🏈 NFL News Agent")
    if days:
        # Not signed in: ask the browser for the cookie. The answer arrives
        # as a rerun; until then hold the form back, so a remembered device
        # never sees it. The button is the way in if the frame never answers.
        seen = _browser_cookie()
        if verify_token(seen, expected):
            st.session_state.authenticated = True
            st.session_state[_PENDING] = True  # renew, as in _session_ok
            st.rerun()
        if seen is None and not st.session_state.get(_SHOW_FORM):
            st.caption("Checking whether this device is signed in…")
            if st.button("Enter the password instead"):
                st.session_state[_SHOW_FORM] = True
                st.rerun()
            st.stop()

    st.markdown("Private dashboard — enter the access password to continue.")
    if days:
        st.caption(f"This device stays signed in for {days} days.")
    with st.form("login_form", clear_on_submit=False):
        pwd = st.text_input("Password", type="password")
        if st.form_submit_button("Enter"):
            if _same(pwd, expected):
                st.session_state.authenticated = True
                st.session_state[_PENDING] = True
                st.rerun()
            else:
                st.error("Incorrect password.")
    st.stop()
