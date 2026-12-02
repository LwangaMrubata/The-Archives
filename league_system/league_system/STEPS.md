# Gqeberha Schools League: Build & Learn Guide

This guide is for **learning**, not just running the code. Read it in order.
The best way to learn is to type things yourself, break them, and fix them.

---

## 0. Run it first (5 minutes)

1. Install Python 3 (python.org) if you don't have it. Check with `python3 --version` (or `python --version` on Windows).
2. Open a terminal **inside the `league_system` folder**.
3. Run `python3 app.py`
4. Open `http://localhost:8000` in your browser. That is what a normal user sees.
5. Open `http://localhost:8000/admin`. Password: `admin123`. That is the admin.
6. Stop the server with `Ctrl + C`.

Play with it for a few minutes (add a school, add a fixture, enter a result and some goals, then watch the table change). You can't understand code for something you haven't used.

---

## 1. The big picture: layers

The project is split so every file has **one job**. This is the most important idea in the whole project.

```
Browser  ──request──▶  server.py        "which function answers this URL? is admin logged in?"
                          │
          ┌───────────────┼────────────────┐
          ▼               ▼                ▼
   public_views.py   admin_views.py    actions.py        VIEWS build HTML, ACTIONS change data
          │               │                │
          └───────┬───────┘                │
                  ▼                        │
     components.py + layout.py             │            reusable HTML pieces + page shell
                  │                        │
                  ▼                        ▼
              logic.py   ◀─────────────────┘            league RULES + read queries
                  │
                  ▼
             database.py  ──▶  league.db                tables + connection
```

Supporting files: `config.py` (settings), `auth.py` (login), `app.py` (start button), `static/style.css` (looks).

**Rule of thumb:** if something is wrong, ask "which layer is wrong?"
- Wrong points in the table? → `logic.py`
- Page looks ugly? → `style.css` or a view
- Bad data got saved? → `actions.py` (validation)
- Page won't open at all? → `server.py` (routes)

---

## 2. Build order (rebuild it yourself, in this order)

Each step: **read** the file, **understand** the concept, then do the **try it** task. Ideal: create a *new empty folder* and retype each file yourself in this order, running a small test after each one. Typing it (not pasting) is where the learning happens.

### Step 1: `config.py` (settings)
**Concept:** keep settings in one place; environment variables (`os.environ.get`).
**Try it:** change `POINTS_WIN` to 2 later (after step 3) and see the table change. Then run `ADMIN_PASSWORD="mypass" python3 app.py` and log in with your new password.

### Step 2: `database.py` (tables)
**Concept:** relational database. Three tables linked by ids (`home_id` points at `schools.id`). A NULL score means "not played yet", so one table gives you both fixtures and results.
**Try it:** open a Python shell in the folder and run:
```python
from database import init_db, get_connection
init_db()
con = get_connection()
for row in con.execute("SELECT * FROM schools"):
    print(dict(row))
```
Then write your own query: all matches played at "Algoa Bay Field".

### Step 3: `logic.py` (the rules)
**Concept:** the table is *calculated*, never stored. Read `standings()` slowly: zero everyone → loop through matches → compute points → sort.
**Try it:** in the Python shell:
```python
from logic import standings, top_scorers
for r in standings(con): print(r["name"], r["pts"])
```
Then change the points for a win and re-run.

### Step 4: `actions.py` (changing data safely)
**Concept:** *validation*. Never trust form input. Raise `ValueError("message")` for bad input.
**Try it:** call `actions.add_school(con, {"name": "Test School"})` in the shell, then call it again and read the error. Why did it fail the second time? (Hint: `UNIQUE` in `database.py`.)

### Step 5: `layout.py` and `components.py` (HTML pieces)
**Concept:** functions that return HTML strings; DRY (Don't Repeat Yourself); **`esc()` prevents XSS attacks**.
**Try it:** temporarily remove `esc()` from one school name in `components.py`, add a school named `<b>Hello</b>`, and see what the browser does. Put `esc()` back. You just saw how XSS works.

### Step 6: `public_views.py` (public pages)
**Concept:** a view = get data → build HTML → wrap in `page()`.
**Try it:** add a line to the school page showing the school's *area* in a bigger font.

### Step 7: `admin_views.py` (forms)
**Concept:** HTML forms. `name="player"` in the form becomes `form["player"]` in Python.
**Try it:** add a "Referee" text box to the add-fixture form. (You'll need a new column too. See Challenge 3.)

### Step 8: `auth.py` (login)
**Concept:** sessions and cookies. Password → random token → cookie → checked on every request.
**Try it:** log in, open your browser dev tools (F12) → Application → Cookies, and find `session`. Delete it and refresh `/admin`. What happens and why?

### Step 9: `server.py` (routing)
**Concept:** the web = requests and responses. GET asks for pages, POST submits forms. Routes are tables mapping URL patterns to functions.
**Try it:** add a new public page `/about` (a route in `PUBLIC_GET` + a function in `public_views.py`).

### Step 10: `app.py` + `static/style.css`
**Concept:** the entry point and CSS.
**Try it:** change `--accent` in `style.css` to a different colour (e.g. `#1d4ed8`). Refresh the browser.

---

## 3. Trace one request (do this on paper!)

Admin saves the result 3–0 for match 7:

1. The browser POSTs `home_score=3&away_score=0` to `/admin/match/7/result`.
2. `server.py → do_POST` reads the form and checks the admin cookie via `auth.py`.
3. `find_route(ADMIN_POST, ...)` matches the pattern and captures `7`.
4. `actions.save_result(con, 7, form)` validates and runs `UPDATE matches ...`.
5. The server redirects to `/admin/match/7?msg=Result saved.`
6. The browser GETs that page; `admin_views.match(7, "Result saved.")` shows the flash message.
7. Next time someone opens `/`, `logic.standings()` recalculates the table with the new result.

---

## 4. Challenges (easy to hard)

Do these **without asking for the answer first**. Struggle a bit. That's the learning.

1. **Easy:** show the venue on the school page's match list.
2. **Easy:** make the table show the top 3 positions with a gold/silver/bronze background (CSS + `components.py`).
3. **Medium: new column.** Add a `round` (matchday number) to matches. You need to change the table (`database.py`), the form (`admin_views.py`), validation (`actions.py`) and the display (`components.py`). Hint: for an existing database, use `ALTER TABLE matches ADD COLUMN round INTEGER`, or delete `league.db` and let it be recreated.
4. **Medium:** a "form guide" on the school page: the last 5 results as W / D / L.
5. **Medium:** a search box on the home page that filters schools by name.
6. **Medium:** edit a school's name (new form + new action + new route).
7. **Hard:** add `season` support, so the table only counts matches from the selected season.
8. **Hard:** multiple admins with their own passwords (new `users` table; store **hashed** passwords, never plain text. Look up `hashlib.pbkdf2_hmac`).
9. **Hard:** write automated tests for `standings()` using Python's `unittest`: create a temporary database, insert known matches, assert the table order.
10. **Stretch:** draw a **Data Flow Diagram** (context diagram, then Level 0) for this system: external entities (Admin, Public user), processes, data stores (the three tables). If you can diagram it, you understand it.

---

## 5. When something breaks

- **Read the error from the bottom up.** The last line says *what* went wrong, the lines above say *where*.
- `ModuleNotFoundError`: you ran Python from the wrong folder. `cd` into `league_system` first.
- `Address already in use`: the server is still running somewhere. Stop it, or use `PORT=8001 python3 app.py`.
- Page shows old data: you probably forgot to refresh, or the server needs restarting after you change Python files (CSS changes only need a refresh).
- Add `print(...)` statements. Boring, and it works.
- Want a fresh start? Stop the server and delete `league.db`.

---

## 6. Where to go next

- Put it online (e.g. PythonAnywhere or a small VPS) so schools can actually use it.
- Learn **Flask**: it replaces most of `server.py` and makes routing much shorter. You'll appreciate it more because you built the hard way first.
- Learn **SQL joins and GROUP BY** properly. `logic.py` uses both.
- Add a proper login (hashed passwords) before putting real data online.

When you get stuck on a challenge, send me **your code and the error** and I'll guide you with hints instead of just handing over the answer.
