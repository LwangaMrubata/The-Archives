"""
actions.py - everything the ADMIN can CHANGE (the "write" side).

logic.py only reads. This file only writes. Splitting reads from writes makes bugs
much easier to find: if data is wrong, you look here; if a page shows the wrong
thing, you look in logic.py or the views.

Every function:
  1. VALIDATES the input (never trust what comes from a web form)
  2. changes the database
  3. returns a short message to show the admin
If the input is bad it raises ValueError("what went wrong") and the server shows that
message instead of crashing.
"""
import sqlite3

from logic import get_match


def add_school(con, form):
    name = form.get("name", "")
    if not name:
        raise ValueError("School name is required.")
    try:
        con.execute("INSERT INTO schools(name, area) VALUES (?, ?)", (name, form.get("area", "")))
        con.commit()
    except sqlite3.IntegrityError:  # the UNIQUE rule on schools.name was broken
        raise ValueError("That school already exists.")
    return f"Added {name}."


def delete_school(con, form):
    con.execute("DELETE FROM schools WHERE id = ?", (int(form.get("id", 0)),))
    con.commit()  # ON DELETE CASCADE also removes that school's matches and goals
    return "School deleted."


def add_match(con, form):
    home, away = int(form.get("home_id") or 0), int(form.get("away_id") or 0)
    if not home or not away:
        raise ValueError("Add schools first.")
    if home == away:
        raise ValueError("Home and away must be different schools.")
    if not form.get("match_date"):
        raise ValueError("Date is required.")
    con.execute(
        "INSERT INTO matches(home_id, away_id, match_date, venue) VALUES (?,?,?,?)",
        (home, away, form["match_date"], form.get("venue", "")))
    con.commit()
    return "Fixture added."


def delete_match(con, form):
    con.execute("DELETE FROM matches WHERE id = ?", (int(form.get("id", 0)),))
    con.commit()
    return "Match deleted."


def save_result(con, match_id, form):
    try:
        home_score, away_score = int(form["home_score"]), int(form["away_score"])
        if home_score < 0 or away_score < 0:
            raise ValueError
    except (KeyError, ValueError):
        raise ValueError("Enter valid scores (0 or more).")
    con.execute("UPDATE matches SET home_score = ?, away_score = ? WHERE id = ?",
                (home_score, away_score, match_id))
    con.commit()
    return "Result saved."


def clear_result(con, match_id, form):
    con.execute("UPDATE matches SET home_score = NULL, away_score = NULL WHERE id = ?", (match_id,))
    con.commit()
    return "Result cleared."


def add_goal(con, match_id, form):
    match = get_match(con, match_id)
    player = form.get("player", "")
    school_id = int(form.get("school_id") or 0)
    if not player:
        raise ValueError("Player name is required.")
    if school_id not in (match["home_id"], match["away_id"]):
        raise ValueError("The goal must be for one of the two teams in this match.")
    minute = int(form["minute"]) if form.get("minute", "").isdigit() else None
    con.execute("INSERT INTO goals(match_id, school_id, player, minute) VALUES (?,?,?,?)",
                (match_id, school_id, player, minute))
    con.commit()
    return f"Goal added for {player}."


def delete_goal(con, match_id, form):
    con.execute("DELETE FROM goals WHERE id = ? AND match_id = ?",
                (int(form.get("id", 0)), match_id))
    con.commit()
    return "Goal removed."
