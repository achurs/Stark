import sqlite3
import os

db_path = os.path.abspath(os.path.join(os.path.dirname(__file__),"..","data","stark_life.db"))
os.makedirs(os.path.dirname(db_path),exist_ok=True)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS episodic_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    event_type TEXT,
    log_entry TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS current_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    mood TEXT DEFAULT 'Normal',
    energy INTEGER DEFAULT 100,
    current_activity TEXT DEFAULT 'Resting'
)
''')

cursor.execute("INSERT OR IGNORE INTO current_state (id, mood, energy, current_activity) VALUES (1, 'Normal', 100, 'Resting')")

conn.commit()
conn.close()
print(f"Database successfully initialized at: {db_path}")