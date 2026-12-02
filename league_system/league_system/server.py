"""
server.py - the WEB layer. It receives requests and decides which function answers them.

How the web works in one paragraph:
Your browser sends a REQUEST (e.g. "GET /results" = "give me the results page").
The server finds the matching function, runs it, and sends back a RESPONSE (HTML).
When you submit a form the browser sends a POST request instead, carrying the form data.

This file has NO league rules and NO HTML. It only does routing and security checks:
"is this URL known?", "is the admin logged in?", "did the action work?".
"""
import os
import re
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import actions
import admin_views
import auth
import public_views
from config import PORT, STATIC_DIR, LEAGUE_NAME, ADMIN_PASSWORD
from database import get_connection
from layout import page

# ---------------------------------------------------------------- route tables
# Each row says: "if the URL matches this pattern, run this function".
# (\d+) captures a number from the URL, e.g. /school/3 -> m.group(1) == "3".
# `lambda m: ...` is just a tiny unnamed function that receives that match object.

PUBLIC_GET = [
    (r"/",             lambda m: public_views.home()),
    (r"/results",      lambda m: public_views.results()),
    (r"/fixtures",     lambda m: public_views.fixtures()),
    (r"/scorers",      lambda m: public_views.scorers()),
    (r"/school/(\d+)", lambda m: public_views.school(int(m.group(1)))),
]

# These need the admin to be logged in. Second argument `msg` is the flash message.
ADMIN_GET = [
    (r"/admin",             lambda m, msg: admin_views.dashboard(msg)),
    (r"/admin/schools",     lambda m, msg: admin_views.schools(msg)),
    (r"/admin/matches",     lambda m, msg: admin_views.matches(msg)),
    (r"/admin/match/(\d+)", lambda m, msg: admin_views.match(int(m.group(1)), msg)),
]

# For POST: (pattern, where to go afterwards, the action to run).
# Actions with a match id in the URL receive it as an extra argument.
ADMIN_POST = [
    (r"/admin/schools/add",    lambda m: "/admin/schools", lambda con, f, m: actions.add_school(con, f)),
    (r"/admin/schools/delete", lambda m: "/admin/schools", lambda con, f, m: actions.delete_school(con, f)),
    (r"/admin/matches/add",    lambda m: "/admin/matches", lambda con, f, m: actions.add_match(con, f)),
    (r"/admin/matches/delete", lambda m: "/admin/matches", lambda con, f, m: actions.delete_match(con, f)),
    (r"/admin/match/(\d+)/result",      lambda m: f"/admin/match/{m.group(1)}",
     lambda con, f, m: actions.save_result(con, int(m.group(1)), f)),
    (r"/admin/match/(\d+)/clear",       lambda m: f"/admin/match/{m.group(1)}",
     lambda con, f, m: actions.clear_result(con, int(m.group(1)), f)),
    (r"/admin/match/(\d+)/goal/add",    lambda m: f"/admin/match/{m.group(1)}",
     lambda con, f, m: actions.add_goal(con, int(m.group(1)), f)),
    (r"/admin/match/(\d+)/goal/delete", lambda m: f"/admin/match/{m.group(1)}",
     lambda con, f, m: actions.delete_goal(con, int(m.group(1)), f)),
]


def find_route(table, path):
    """Return (row, match) for the first pattern that fits the whole path."""
    for row in table:
        m = re.fullmatch(row[0], path)
        if m:
            return row, m
    return None, None


# ---------------------------------------------------------------- the handler
class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):  # silence the default per-request logging
        pass

    # ---- small helpers for sending responses
    def send_html(self, content, status=200, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content)

    def redirect(self, url, headers=None):
        self.send_response(303)  # 303 = "go look at this other URL"
        self.send_header("Location", url)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def not_found(self):
        self.send_html(page("Not found", '<div class="card"><h2>Page not found</h2></div>'), 404)

    def send_static(self, path):
        # basename() strips any "../" so nobody can read files outside /static
        file_path = os.path.join(STATIC_DIR, os.path.basename(path))
        if not os.path.isfile(file_path):
            return self.not_found()
        with open(file_path, "rb") as f:
            data = f.read()
        kind = "text/css" if file_path.endswith(".css") else "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_form(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8")
        parsed = urllib.parse.parse_qs(raw, keep_blank_values=True)
        return {key: values[0].strip() for key, values in parsed.items()}

    def go_with_message(self, path, message):
        self.redirect(path + "?msg=" + urllib.parse.quote(message))

    def is_admin(self):
        return auth.is_logged_in(self.headers.get("Cookie"))

    # ---- GET: the browser asks for a page
    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path.rstrip("/") or "/"
        msg = urllib.parse.parse_qs(url.query).get("msg", [""])[0]

        if path.startswith("/static/"):
            return self.send_static(path)

        row, m = find_route(PUBLIC_GET, path)
        if row:
            content = row[1](m)
            return self.send_html(content) if content else self.not_found()

        if path == "/admin/login":
            return self.send_html(admin_views.login())
        if path == "/admin/logout":
            return self.redirect("/", {"Set-Cookie": "session=; Max-Age=0; Path=/"})

        if path.startswith("/admin"):
            if not self.is_admin():
                return self.redirect("/admin/login")
            row, m = find_route(ADMIN_GET, path)
            if row:
                content = row[1](m, msg)
                return self.send_html(content) if content else self.not_found()

        self.not_found()

    # ---- POST: the browser submits a form
    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path.rstrip("/")
        form = self.read_form()

        if path == "/admin/login":
            if auth.check_password(form.get("password", "")):
                token = auth.create_session()
                return self.redirect("/admin", {
                    "Set-Cookie": f"session={token}; HttpOnly; SameSite=Strict; Path=/"})
            return self.send_html(admin_views.login("Wrong password."), 401)

        # Every other POST is an admin action, so check the login FIRST.
        if not self.is_admin():
            return self.redirect("/admin/login")

        row, m = find_route(ADMIN_POST, path)
        if not row:
            return self.not_found()

        _, where_to, run_action = row
        redirect_path = where_to(m)
        con = get_connection()
        try:
            message = run_action(con, form, m)
        except ValueError as problem:  # bad input - show the reason to the admin
            message = str(problem)
        finally:
            con.close()
        self.go_with_message(redirect_path, message)


def run():
    if ADMIN_PASSWORD == "admin123":
        print("WARNING: using the default admin password. Set ADMIN_PASSWORD before going live.")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"{LEAGUE_NAME} running on http://localhost:{PORT}   (admin: /admin)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
