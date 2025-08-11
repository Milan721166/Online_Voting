import sqlite3

with sqlite3.connect("database.db") as conn:
    conn.execute('''CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    image TEXT,
                    votes INTEGER DEFAULT 0)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS voting_status (status INTEGER DEFAULT 0)''')
    conn.execute("INSERT INTO voting_status (status) VALUES (0)")
    conn.commit()

print("Database initialized.")
