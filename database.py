import sqlite3

try:
    # Connect to database
    conn = sqlite3.connect("voting.db")
    cursor = conn.cursor()

    # ---------------- USERS TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        password TEXT,
        voted INTEGER DEFAULT 0
    )
    """)

    # ---------------- CANDIDATES TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,         -- UNIQUE constraint added to prevent future duplicates
        party TEXT,
        votes INTEGER DEFAULT 0
    )
    """)

    # ---------------- Remove existing duplicates ----------------
    # Keep only first entry, delete rest
    cursor.execute("""
    DELETE FROM candidates
    WHERE id NOT IN (
        SELECT MIN(id) FROM candidates GROUP BY name
    )
    """)

    conn.commit()
    print("Database and tables created successfully, duplicates removed if any.")

except sqlite3.Error as e:
    print("Database error:", e)

finally:
    cursor.close()
    conn.close()