#database initializization to create posts and users dbs
import sqlite3

conn = sqlite3.connect('app.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    body TEXT,
    author TEXT
)
''')

# Insert demo user (plaintext password)
try:
    c.execute("INSERT INTO users (username, password) VALUES ('alice', 'password123')")
    c.execute("INSERT INTO users (username, password) VALUES ('bob', 'hunter2')")
except Exception:
    pass

conn.commit()
conn.close()
print("Database initialized.")
