"""
public_views.py - the pages ANYONE can see.

A "view" does three things:
  1. ask logic.py for the data
  2. turn that data into HTML (using components.py for the repeated bits)
  3. wrap it with layout.page()
Views contain no league rules and no SQL. They only decide what the page looks like.
"""
from database import get_connection
from layout import page, esc
from logic import (standings, recent_results, upcoming_fixtures, top_scorers, get_school,
                   matches_for_school, scorers_for_school)
from components import standings_table, scorers_table, match_list


def home():
    con = get_connection()
    rows = standings(con)
    body = (
        '<div class="card"><h2>League table</h2>'
        + (standings_table(rows) if rows else '<p class="muted">No schools yet.</p>') + "</div>"
        '<div class="card"><h2>Latest results</h2>'
        + match_list(con, recent_results(con, 5), "No results yet.") + "</div>"
        '<div class="card"><h2>Upcoming fixtures</h2>'
        + match_list(con, upcoming_fixtures(con, 5), "No fixtures scheduled.") + "</div>"
        '<div class="card"><h2>Top scorers</h2>' + scorers_table(top_scorers(con, 5))
        + '<p><a href="/scorers">See full list</a></p></div>'
    )
    con.close()
    return page("Standings", body)


def results():
    con = get_connection()
    body = '<div class="card"><h2>Results</h2>' + match_list(con, recent_results(con), "No results yet.") + "</div>"
    con.close()
    return page("Results", body)


def fixtures():
    con = get_connection()
    body = ('<div class="card"><h2>Upcoming fixtures</h2>'
            + match_list(con, upcoming_fixtures(con), "No fixtures scheduled.") + "</div>")
    con.close()
    return page("Fixtures", body)


def scorers():
    con = get_connection()
    body = '<div class="card"><h2>Top scorers</h2>' + scorers_table(top_scorers(con)) + "</div>"
    con.close()
    return page("Top scorers", body)


def school(school_id):
    """Returns None if there is no such school (the server then shows a 404 page)."""
    con = get_connection()
    s = get_school(con, school_id)
    if not s:
        con.close()
        return None

    rows = standings(con)
    position = next(i for i, r in enumerate(rows, start=1) if r["id"] == school_id)
    me = rows[position - 1]
    area = f' <span class="muted">({esc(s["area"])})</span>' if s["area"] else ""

    stats = [("Position", position), ("Played", me["p"]), ("Won", me["w"]), ("Drawn", me["d"]),
             ("Lost", me["l"]), ("Goals", f'{me["gf"]}:{me["ga"]}'), ("Points", me["pts"])]
    stat_boxes = "".join(f'<div class="stat"><b>{v}</b>{label}</div>' for label, v in stats)

    scorers_rows = scorers_for_school(con, school_id)
    if scorers_rows:
        scorers_html = ("<table><tr><th>Player</th><th class='n'>Goals</th></tr>" + "".join(
            f"<tr><td>{esc(x['player'])}</td><td class='n'>{x['goals']}</td></tr>" for x in scorers_rows)
            + "</table>")
    else:
        scorers_html = '<p class="muted">No goals recorded.</p>'

    body = (f'<div class="card"><h2>{esc(s["name"])}{area}</h2><div class="stats">{stat_boxes}</div></div>'
            '<div class="card"><h2>Matches</h2>'
            + match_list(con, matches_for_school(con, school_id), "No matches.") + "</div>"
            f'<div class="card"><h2>Scorers</h2>{scorers_html}</div>')
    con.close()
    return page(s["name"], body)
