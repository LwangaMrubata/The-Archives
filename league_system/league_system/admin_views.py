"""
admin_views.py - the pages only the ADMIN can see (the server checks login first).

These pages are mostly HTML <form>s. A form has:
  action="..."  -> which URL the data is sent to
  method="post" -> send it hidden in the request body (not in the URL)
  name="..."    -> each input's name becomes the key you read in actions.py
                   (e.g. <input name="player"> -> form["player"])
"""
from database import get_connection
from layout import page, esc
from logic import (all_schools, all_matches, get_match, goals_for_match, upcoming_fixtures,
                   dashboard_counts, is_played)


def login(error=""):
    err = f'<div class="flash">{esc(error)}</div>' if error else ""
    body = f"""<div class="card" style="max-width:380px;margin:2rem auto"><h2>Admin login</h2>{err}
    <form method="post" action="/admin/login"><label>Password</label>
    <input type="password" name="password" autofocus required style="width:100%">
    <p><button>Log in</button></p></form></div>"""
    return page("Admin login", body)


def dashboard(flash=""):
    con = get_connection()
    boxes = "".join(f'<div class="stat"><b>{v}</b>{label}</div>' for label, v in dashboard_counts(con).items())
    pending = upcoming_fixtures(con, 10)
    if pending:
        pending_html = "".join(
            f'<div class="match"><span>{esc(m["match_date"])} &middot; <b>{esc(m["home"])}</b> vs '
            f'<b>{esc(m["away"])}</b></span>'
            f'<a class="btn ghost" href="/admin/match/{m["id"]}">Enter result</a></div>' for m in pending)
    else:
        pending_html = '<p class="muted">Nothing pending.</p>'
    body = (f'<div class="card"><h2>Dashboard</h2><div class="stats">{boxes}</div>'
            '<p><a class="btn" href="/admin/schools">Manage schools</a> '
            '<a class="btn" href="/admin/matches">Manage matches</a></p></div>'
            f'<div class="card"><h2>Waiting for a result</h2>{pending_html}</div>')
    con.close()
    return page("Admin", body, admin=True, flash=flash)


def schools(flash=""):
    con = get_connection()
    rows = "".join(
        f'<tr><td>{esc(s["name"])}</td><td>{esc(s["area"] or "")}</td><td>'
        '<form class="inline" method="post" action="/admin/schools/delete" '
        "onsubmit=\"return confirm('Delete this school and ALL its matches and goals?')\">"
        f'<input type="hidden" name="id" value="{s["id"]}"><button class="danger">Delete</button></form></td></tr>'
        for s in all_schools(con))
    body = ("""<div class="card"><h2>Add school</h2><form method="post" action="/admin/schools/add"><div class="row">
    <div><label>School name</label><input name="name" required></div>
    <div><label>Area (optional)</label><input name="area"></div>
    <div><button>Add school</button></div></div></form></div>"""
            f'<div class="card"><h2>Schools</h2><table><tr><th>Name</th><th>Area</th><th></th></tr>{rows}</table></div>')
    con.close()
    return page("Schools", body, admin=True, flash=flash)


def _options(schools_list):
    return "".join(f'<option value="{s["id"]}">{esc(s["name"])}</option>' for s in schools_list)


def matches(flash=""):
    con = get_connection()
    options = _options(all_schools(con))
    items = []
    for m in all_matches(con):
        status = (f'<span class="score">{m["home_score"]} - {m["away_score"]}</span>'
                  if is_played(m) else '<span class="muted">not played</span>')
        items.append(
            f'<div class="match"><span>{esc(m["match_date"])} &middot; <b>{esc(m["home"])}</b> {status} '
            f'<b>{esc(m["away"])}</b></span><span>'
            f'<a class="btn ghost" href="/admin/match/{m["id"]}">Result &amp; goals</a> '
            '<form class="inline" method="post" action="/admin/matches/delete" '
            "onsubmit=\"return confirm('Delete this match?')\">"
            f'<input type="hidden" name="id" value="{m["id"]}"><button class="danger">Delete</button></form></span></div>')
    body = (f"""<div class="card"><h2>Add fixture</h2><form method="post" action="/admin/matches/add"><div class="row">
    <div><label>Home</label><select name="home_id">{options}</select></div>
    <div><label>Away</label><select name="away_id">{options}</select></div>
    <div><label>Date</label><input type="date" name="match_date" required></div>
    <div><label>Venue</label><input name="venue"></div>
    <div><button>Add fixture</button></div></div></form></div>"""
            '<div class="card"><h2>All matches</h2>' + ("".join(items) or '<p class="muted">No matches yet.</p>') + "</div>")
    con.close()
    return page("Matches", body, admin=True, flash=flash)


def match(match_id, flash=""):
    """Enter the result and goal scorers for ONE match. Returns None if the match doesn't exist."""
    con = get_connection()
    m = get_match(con, match_id)
    if not m:
        con.close()
        return None
    hs = m["home_score"] if m["home_score"] is not None else ""
    as_ = m["away_score"] if m["away_score"] is not None else ""
    venue = f"&middot; {esc(m['venue'])}" if m["venue"] else ""

    clear_btn = ""
    if is_played(m):
        clear_btn = (f'<form method="post" action="/admin/match/{match_id}/clear" style="margin-top:.6rem" '
                     "onsubmit=\"return confirm('Clear this result?')\">"
                     '<button class="ghost">Clear result (mark as not played)</button></form>')

    teams = _options([{"id": m["home_id"], "name": m["home"]}, {"id": m["away_id"], "name": m["away"]}])
    goal_rows = "".join(
        f'<tr><td>{esc(g["player"])}</td><td>{esc(g["school"])}</td>'
        f'<td class="n">{g["minute"] if g["minute"] is not None else ""}</td><td>'
        f'<form class="inline" method="post" action="/admin/match/{match_id}/goal/delete">'
        f'<input type="hidden" name="id" value="{g["id"]}"><button class="danger">Remove</button></form></td></tr>'
        for g in goals_for_match(con, match_id))
    goals_html = (f"<table><tr><th>Player</th><th>School</th><th class='n'>Min</th><th></th></tr>{goal_rows}</table>"
                  if goal_rows else '<p class="muted">No goals recorded.</p>')

    body = (f"""<div class="card"><h2>{esc(m["home"])} vs {esc(m["away"])}</h2>
    <p class="muted">{esc(m["match_date"])} {venue}</p>
    <form method="post" action="/admin/match/{match_id}/result"><div class="row">
    <div><label>{esc(m["home"])} goals</label><input type="number" name="home_score" min="0" value="{hs}" required style="width:110px"></div>
    <div><label>{esc(m["away"])} goals</label><input type="number" name="away_score" min="0" value="{as_}" required style="width:110px"></div>
    <div><button>Save result</button></div></div></form>{clear_btn}</div>
    <div class="card"><h2>Goal scorers</h2>
    <form method="post" action="/admin/match/{match_id}/goal/add"><div class="row">
    <div><label>Player</label><input name="player" required></div>
    <div><label>For</label><select name="school_id">{teams}</select></div>
    <div><label>Minute</label><input type="number" name="minute" min="1" max="130" style="width:90px"></div>
    <div><button>Add goal</button></div></div></form><br>{goals_html}</div>
    <p><a href="/admin/matches">&larr; Back to matches</a></p>""")
    con.close()
    return page("Match", body, admin=True, flash=flash)
