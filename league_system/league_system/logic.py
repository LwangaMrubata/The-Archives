"""
logic.py - the LEAGUE RULES and all the READ queries.

This file answers questions like "what does the table look like?" and "who are the
top scorers?". It never produces HTML and never handles web requests. Keeping it that
way means you could reuse it in a mobile app or a script and it would still work.

The big idea in this file: the standings table is NOT stored anywhere. We CALCULATE it
from the matches every time. That means it can never get out of sync with the results.
"""
from config import POINTS_WIN, POINTS_DRAW

# The same SELECT is used in many places, so we write it once.
# It joins the schools table twice: once for the home team, once for the away team.
MATCH_SQL = """
    SELECT m.*, h.name AS home, a.name AS away
    FROM matches m
    JOIN schools h ON h.id = m.home_id
    JOIN schools a ON a.id = m.away_id
"""
PLAYED = "m.home_score IS NOT NULL AND m.away_score IS NOT NULL"
NOT_PLAYED = "(m.home_score IS NULL OR m.away_score IS NULL)"


def is_played(match):
    return match["home_score"] is not None and match["away_score"] is not None


def _limit(sql, params, limit):
    if limit:
        return sql + " LIMIT ?", params + (limit,)
    return sql, params


# ------------------------------------------------------------------ standings
def standings(con):
    """Return a list of dicts, one per school, sorted like a real league table."""
    # Step 1: start every school on zeros (so schools with no games still appear).
    table = {}
    for s in con.execute("SELECT id, name FROM schools"):
        table[s["id"]] = {"id": s["id"], "name": s["name"],
                          "p": 0, "w": 0, "d": 0, "l": 0, "gf": 0, "ga": 0}

    # Step 2: go through every PLAYED match and update both teams.
    for m in con.execute(f"SELECT * FROM matches m WHERE {PLAYED}"):
        home, away = table[m["home_id"]], table[m["away_id"]]
        hs, as_ = m["home_score"], m["away_score"]

        home["p"] += 1
        away["p"] += 1
        home["gf"] += hs
        home["ga"] += as_
        away["gf"] += as_
        away["ga"] += hs

        if hs > as_:
            home["w"] += 1
            away["l"] += 1
        elif hs < as_:
            away["w"] += 1
            home["l"] += 1
        else:
            home["d"] += 1
            away["d"] += 1

    # Step 3: work out goal difference and points.
    rows = list(table.values())
    for r in rows:
        r["gd"] = r["gf"] - r["ga"]
        r["pts"] = r["w"] * POINTS_WIN + r["d"] * POINTS_DRAW

    # Step 4: sort. The minus signs make "bigger is better" sort first.
    # Tie-breakers in order: points, goal difference, goals scored, then name.
    rows.sort(key=lambda r: (-r["pts"], -r["gd"], -r["gf"], r["name"].lower()))
    return rows


# ------------------------------------------------------------------ scorers
def top_scorers(con, limit=None):
    sql = """
        SELECT g.player, s.name AS school, s.id AS school_id, COUNT(*) AS goals
        FROM goals g JOIN schools s ON s.id = g.school_id
        GROUP BY g.player, g.school_id
        ORDER BY goals DESC, g.player ASC
    """
    sql, params = _limit(sql, (), limit)
    return con.execute(sql, params).fetchall()


def scorers_for_school(con, school_id):
    return con.execute(
        "SELECT player, COUNT(*) AS goals FROM goals WHERE school_id = ? "
        "GROUP BY player ORDER BY goals DESC, player", (school_id,)).fetchall()


def goals_for_match(con, match_id):
    return con.execute(
        "SELECT g.*, s.name AS school FROM goals g JOIN schools s ON s.id = g.school_id "
        "WHERE g.match_id = ? ORDER BY COALESCE(g.minute, 999), g.id", (match_id,)).fetchall()


# ------------------------------------------------------------------ matches
def recent_results(con, limit=None):
    sql = MATCH_SQL + f" WHERE {PLAYED} ORDER BY m.match_date DESC, m.id DESC"
    sql, params = _limit(sql, (), limit)
    return con.execute(sql, params).fetchall()


def upcoming_fixtures(con, limit=None):
    sql = MATCH_SQL + f" WHERE {NOT_PLAYED} ORDER BY m.match_date ASC, m.id ASC"
    sql, params = _limit(sql, (), limit)
    return con.execute(sql, params).fetchall()


def all_matches(con):
    return con.execute(MATCH_SQL + " ORDER BY m.match_date DESC, m.id DESC").fetchall()


def get_match(con, match_id):
    return con.execute(MATCH_SQL + " WHERE m.id = ?", (match_id,)).fetchone()


def matches_for_school(con, school_id):
    return con.execute(
        MATCH_SQL + " WHERE m.home_id = ? OR m.away_id = ? ORDER BY m.match_date DESC, m.id DESC",
        (school_id, school_id)).fetchall()


# ------------------------------------------------------------------ schools
def all_schools(con):
    return con.execute("SELECT * FROM schools ORDER BY name").fetchall()


def get_school(con, school_id):
    return con.execute("SELECT * FROM schools WHERE id = ?", (school_id,)).fetchone()


# ------------------------------------------------------------------ dashboard
def dashboard_counts(con):
    one = lambda sql: con.execute(sql).fetchone()[0]
    return {
        "Schools": one("SELECT COUNT(*) FROM schools"),
        "Matches": one("SELECT COUNT(*) FROM matches"),
        "Results in": one(f"SELECT COUNT(*) FROM matches m WHERE {PLAYED}"),
        "Goals logged": one("SELECT COUNT(*) FROM goals"),
    }
