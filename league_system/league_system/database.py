"""
database.py - the DATABASE layer. It knows how to connect and what tables exist.
Nothing else in the project writes CREATE TABLE statements.

Three tables and how they connect (this is a "relational" design):

    schools            matches                         goals
    -------            -------                         -----
    id  <------------  home_id                         id
    name  <----------  away_id                         match_id ----> matches.id
    area               match_date                      school_id ---> schools.id
                       home_score / away_score         player, minute

A match does not store the school NAME, only the school's id. That way, if you fix a
spelling mistake in a school's name, it updates everywhere automatically.

If home_score/away_score are NULL the match has not been played yet. That one idea
gives us both "fixtures" (NULL) and "results" (not NULL) from a single table.
"""
import sqlite3

from config import DB_PATH


def get_connection():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row  # lets us write row["name"] instead of row[1]
    con.execute("PRAGMA foreign_keys = ON")  # makes ON DELETE CASCADE actually work
    return con


def init_db():
    """Create the tables if they don't exist yet. Safe to run every time the app starts."""
    con = get_connection()
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS schools (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            area TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS matches (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            home_id    INTEGER NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
            away_id    INTEGER NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
            match_date TEXT NOT NULL,
            venue      TEXT DEFAULT '',
            home_score INTEGER,
            away_score INTEGER
        );

        CREATE TABLE IF NOT EXISTS goals (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id  INTEGER NOT NULL REFERENCES matches(id) ON DELETE CASCADE,
            school_id INTEGER NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
            player    TEXT NOT NULL,
            minute    INTEGER
        );
        """
    )
    if con.execute("SELECT COUNT(*) FROM schools").fetchone()[0] == 0:
        seed_sample_data(con)
    con.commit()
    con.close()


def seed_sample_data(con):
    """Made-up data so the site isn't empty on first run. Delete it from the admin page."""
    schools = [
        ("Algoa Bay High", "Central"),
        ("Baakens Valley Secondary", "Walmer"),
        ("Humewood Academy", "Humewood"),
        ("Korsten Technical High", "Korsten"),
        ("Despatch Comprehensive", "Despatch"),
        ("Motherwell Heights High", "Motherwell"),
    ]
    for name, area in schools:
        con.execute("INSERT INTO schools(name, area) VALUES (?, ?)", (name, area))

    # (home_id, away_id, date, venue, home_score, away_score)  None = not played yet
    matches = [
        (1, 2, "2026-08-08", "Algoa Bay Field", 2, 1),
        (3, 4, "2026-08-08", "Humewood Ground", 0, 0),
        (5, 6, "2026-08-09", "Despatch Stadium", 3, 2),
        (2, 3, "2026-08-15", "Baakens Field", 1, 1),
        (4, 1, "2026-08-15", "Korsten Park", 0, 2),
        (6, 5, "2026-08-16", "Motherwell Ground", 1, 0),
        (1, 3, "2026-11-14", "Algoa Bay Field", None, None),
        (2, 4, "2026-11-14", "Baakens Field", None, None),
    ]
    for m in matches:
        con.execute(
            "INSERT INTO matches(home_id, away_id, match_date, venue, home_score, away_score)"
            " VALUES (?,?,?,?,?,?)", m)

    # (match_id, school_id, player, minute)
    goals = [
        (1, 1, "Sipho Dlamini", 12), (1, 1, "Sipho Dlamini", 55), (1, 2, "Ryan Peters", 70),
        (3, 5, "Thabo Nkosi", 10), (3, 5, "Thabo Nkosi", 33), (3, 5, "Lwazi Mbeki", 80),
        (3, 6, "Aya Jacobs", 20), (3, 6, "Aya Jacobs", 66),
        (4, 2, "Ryan Peters", 40), (4, 3, "Jason Naidoo", 77),
        (5, 1, "Sipho Dlamini", 18), (5, 1, "Kyle Adams", 62),
        (6, 6, "Aya Jacobs", 49),
    ]
    for g in goals:
        con.execute("INSERT INTO goals(match_id, school_id, player, minute) VALUES (?,?,?,?)", g)
