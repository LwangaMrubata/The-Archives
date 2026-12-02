"""
components.py - small reusable HTML pieces (tables, match rows).

The same standings table appears on the home page and could appear elsewhere. Instead of
copy-pasting the HTML, we write a function once and call it wherever we need it.
This idea is called DRY: "Don't Repeat Yourself".
"""
from layout import esc
from logic import is_played, goals_for_match


def standings_table(rows):
    out = ['<table><tr><th class="n">#</th><th>School</th><th class="n">P</th><th class="n">W</th>'
           '<th class="n">D</th><th class="n">L</th><th class="n">GF</th><th class="n">GA</th>'
           '<th class="n">GD</th><th class="n">Pts</th></tr>']
    for position, r in enumerate(rows, start=1):
        leader = ' class="top"' if position == 1 and r["p"] > 0 else ""
        out.append(
            f'<tr{leader}><td class="n">{position}</td>'
            f'<td><a href="/school/{r["id"]}">{esc(r["name"])}</a></td>'
            f'<td class="n">{r["p"]}</td><td class="n">{r["w"]}</td><td class="n">{r["d"]}</td>'
            f'<td class="n">{r["l"]}</td><td class="n">{r["gf"]}</td><td class="n">{r["ga"]}</td>'
            f'<td class="n">{r["gd"]:+d}</td><td class="n"><b>{r["pts"]}</b></td></tr>')
    out.append("</table>")
    return "".join(out)


def scorers_table(rows):
    if not rows:
        return '<p class="muted">No goals recorded yet.</p>'
    out = ['<table><tr><th class="n">#</th><th>Player</th><th>School</th><th class="n">Goals</th></tr>']
    for position, r in enumerate(rows, start=1):
        out.append(
            f'<tr><td class="n">{position}</td><td>{esc(r["player"])}</td>'
            f'<td><a href="/school/{r["school_id"]}">{esc(r["school"])}</a></td>'
            f'<td class="n"><b>{r["goals"]}</b></td></tr>')
    out.append("</table>")
    return "".join(out)


def _scorers_line(con, match):
    goals = goals_for_match(con, match["id"])
    if not goals:
        return ""

    def side(school_id):
        names = [esc(g["player"]) + (f" {g['minute']}'" if g["minute"] is not None else "")
                 for g in goals if g["school_id"] == school_id]
        return ", ".join(names) or "-"

    return (f'<div class="muted" style="flex-basis:100%">&#9917; {esc(match["home"])}: '
            f'{side(match["home_id"])} &nbsp;|&nbsp; {esc(match["away"])}: {side(match["away_id"])}</div>')


def match_row(con, match):
    """One line: date - Home [score] Away, plus scorers if the match was played."""
    if is_played(match):
        middle = f'<span class="score">{match["home_score"]} - {match["away_score"]}</span>'
        scorers = _scorers_line(con, match)
    else:
        middle = '<span class="muted">vs</span>'
        scorers = ""
    venue = f' &middot; {esc(match["venue"])}' if match["venue"] else ""
    return (f'<div class="match"><span class="muted">{esc(match["match_date"])}{venue}</span>'
            f'<span class="teams">{esc(match["home"])} {middle} {esc(match["away"])}</span>{scorers}</div>')


def match_list(con, matches, empty_text):
    if not matches:
        return f'<p class="muted">{empty_text}</p>'
    return "".join(match_row(con, m) for m in matches)
