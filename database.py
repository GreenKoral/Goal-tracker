import sqlite3
from datetime import datetime
from models import Goal, Note

DB_NAME = "goals.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                deadline TEXT NOT NULL,
                class TEXT NOT NULL,
                progress INTEGER DEFAULT 0
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                progress_at_time INTEGER NOT NULL,
                date TEXT NOT NULL,
                FOREIGN KEY (goal_id) REFERENCES goals (id) ON DELETE CASCADE
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS achievements_shown (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                achievement_id TEXT UNIQUE NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        conn.commit()

def get_all_goals():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM goals ORDER BY id")
        rows = cursor.fetchall()
        goals = []
        for row in rows:
            cursor.execute("SELECT * FROM notes WHERE goal_id = ?", (row['id'],))
            notes_rows = cursor.fetchall()
            notes = [Note(n['text'], n['progress_at_time'], n['date']) for n in notes_rows]
            goal = Goal(row['name'], row['deadline'], row['class'], row['progress'], notes, row['id'])
            goals.append(goal)
        return goals

def add_goal(goal):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO goals (name, deadline, class, progress)
            VALUES (?, ?, ?, ?)
        ''', (goal.name, goal.deadline, goal.goal_class, goal.progress))
        goal_id = cursor.lastrowid
        for note in goal.notes:
            cursor.execute('''
                INSERT INTO notes (goal_id, text, progress_at_time, date)
                VALUES (?, ?, ?, ?)
            ''', (goal_id, note.text, note.progress_at_time, note.date))
        conn.commit()
        return goal_id

def update_goal_progress(goal_id, progress):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE goals SET progress = ? WHERE id = ?", (progress, goal_id))
        conn.commit()

def add_note_to_goal(goal_id, note):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO notes (goal_id, text, progress_at_time, date)
            VALUES (?, ?, ?, ?)
        ''', (goal_id, note.text, note.progress_at_time, note.date))
        conn.commit()

def delete_goal(goal_id):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        conn.commit()

def get_goal_by_id(goal_id):
    goals = get_all_goals()
    for goal in goals:
        if goal.id == goal_id:
            return goal
    return None

def get_shown_achievements():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT achievement_id FROM achievements_shown")
        rows = cursor.fetchall()
        return [row[0] for row in rows]

def add_shown_achievement(achievement_id):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO achievements_shown (achievement_id) VALUES (?)", (achievement_id,))
        conn.commit()

def save_chat_message(role, message):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO chat_messages (role, message, timestamp)
            VALUES (?, ?, ?)
        ''', (role, message, timestamp))
        conn.commit()

def get_chat_history(limit=50):
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT role, message, timestamp FROM chat_messages
            ORDER BY id DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        return list(reversed(rows))