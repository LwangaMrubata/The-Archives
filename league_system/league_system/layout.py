"""
layout.py - the page "shell" that EVERY page shares (header, menu, footer).

Write the shell once, and every page automatically gets the same look and menu.
Each view only has to build its own <main> content and pass it to page().

esc() is important for SECURITY. If someone registers a school called
<script>alert(1)</script>, esc() turns the < and > into harmless text so the browser
shows it instead of running it. ALWAYS esc() anything that came from a user.
"""
import html

from config import LEAGUE_NAME

esc = html.escape

PUBLIC_NAV = [("/", "Standings"), ("/results", "Results"), ("/fixtures", "Fixtures"),
              ("/scorers", "Top scorers"), ("/admin", "Admin")]
ADMIN_NAV = [("/admin", "Dashboard"), ("/admin/schools", "Schools"), ("/admin/matches", "Matches"),
             ("/", "Public site"), ("/admin/logout", "Log out")]


def page(title, body, admin=False, flash=""):
    """Wrap `body` (a string of HTML) in a full web page. Returns bytes ready to send."""
    nav = "".join(f'<a href="{url}">{label}</a>' for url, label in (ADMIN_NAV if admin else PUBLIC_NAV))
    flash_html = f'<div class="flash">{esc(flash)}</div>' if flash else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{esc(title)} - {esc(LEAGUE_NAME)}</title>
  <link rel="stylesheet" href="/static/style.css">
</head>
<body>
  <header><div class="wrap"><h1>&#9917; {esc(LEAGUE_NAME)}</h1><nav>{nav}</nav></div></header>
  <main class="wrap">{flash_html}{body}</main>
</body>
</html>"""
    return doc.encode("utf-8")
