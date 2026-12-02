"""
auth.py - who is allowed into the admin area?

How login works (this is how almost every website does it):
  1. You send the password.
  2. If correct, the server makes a long random "session token" and remembers it.
  3. The token is sent to your browser as a cookie.
  4. On every later request your browser sends the cookie back, and the server checks
     "do I know this token?". If yes, you are the admin.

The passwords/tokens are never stored in the page itself, and the token is random so
nobody can guess it.

Limitation (good to know for your own learning): sessions live in memory, so
restarting the server logs everyone out. A bigger system would store them in the database.
"""
import secrets

from config import ADMIN_PASSWORD

_sessions = set()


def check_password(password):
    # compare_digest compares in constant time, which stops "timing attacks".
    return secrets.compare_digest(password, ADMIN_PASSWORD)


def create_session():
    token = secrets.token_urlsafe(32)
    _sessions.add(token)
    return token


def is_logged_in(cookie_header):
    """cookie_header looks like: 'session=abc123; other=xyz'"""
    for part in (cookie_header or "").split(";"):
        name, _, value = part.strip().partition("=")
        if name == "session" and value in _sessions:
            return True
    return False
