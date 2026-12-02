"""
app.py - the START button. Run this file:   python3 app.py

It is deliberately tiny. All the real work lives in the other files.
"""
from database import init_db
from server import run

if __name__ == "__main__":
    init_db()  # make sure the tables exist
    run()      # start listening for browsers
