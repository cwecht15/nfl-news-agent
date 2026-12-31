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
"""

import hashlib
import hmac
import inspect
import json
import logging
import time

import streamlit as st

logger = logging.getLogger(__name__)

COOKIE_NAME = "nfl_agent_auth"
REMEMBER_DAYS = 90
_DAY = 86400
_PENDING = "_auth_cookie_pending"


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


def _emit_cookie(token: str, max_age: int) -> None:
    """Set the cookie from the browser. A failure only costs the remembering."""
    try:
        in_page = "unsafe_allow_javascript" in inspect.signature(st.html).parameters
        # st.html runs in the app's own document; the component is an iframe.
        window = "window" if in_page else "window.parent"
        cookie = f"{COOKIE_NAME}={token}; max-age={max_age}; path=/; SameSite=Lax"
        script = (
            f"<script>{window}.document.cookie = {json.dumps(cookie)} + "
            f"({window}.location.protocol === 'https:' ? '; Secure' : '');</script>"
        )
        if in_page:
            st.html(script, unsafe_allow_javascript=True)
        else:
            import streamlit.components.v1 as components
            components.html(script, height=0)
    except Exception:
        logger.warning("Could not set the remember-device cookie", exc_info=True)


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


def require_password() -> None:
    expected = _expected_password()
    if expected is None:
        return

    days = _remember_days()
    if _session_ok(expected):
        # Emitted here, on the run after the login: a script sent just before
        # st.rerun() never reaches the browser. The pop makes it once.
        if st.session_state.pop(_PENDING, False) and days:
            _emit_cookie(make_token(expected, days=days), days * _DAY)
        return

    st.title("🏈 NFL News Agent")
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
