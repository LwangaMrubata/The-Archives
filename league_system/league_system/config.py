"""
config.py - all the settings in ONE place.

Why a separate file?
If you want to change the port or the league name, you come here and nowhere else.
The os.environ.get(...) pattern means: "use the environment variable if it exists,
otherwise use the default value".
"""
import os

# Folder this file lives in. Handy for building paths that work on any computer.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.environ.get("LEAGUE_DB", os.path.join(BASE_DIR, "league.db"))
STATIC_DIR = os.path.join(BASE_DIR, "static")

LEAGUE_NAME = os.environ.get("LEAGUE_NAME", "Gqeberha Schools League")
PORT = int(os.environ.get("PORT", "8000"))

# Change this before anyone else uses the system!
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# Points system (change these if your league scores differently)
POINTS_WIN = 3
POINTS_DRAW = 1
