
import sqlite3
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DB_PATH = DATA_DIR / "planner.db"


# Database connection
def get_connection():

    DATA_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# Create database table
def initialize_db():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            priority TEXT DEFAULT 'Medium',
            category TEXT DEFAULT 'General',
            due_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()


# Add new task
def add_task_db(title, priority="Medium",
                category="General", due_date=None):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tasks (title, priority, category, due_date)
        VALUES (?, ?, ?, ?)
    """, (title, priority, category, due_date))

    task_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return task_id


# Get all tasks
def get_all_tasks():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")

    rows = cursor.fetchall()

    tasks = [dict(row) for row in rows]

    connection.close()

    return tasks


# Update task status
def update_task_status(task_id, completed):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tasks
        SET completed = ?
        WHERE id = ?
    """, (int(completed), task_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


# Edit task title
def update_task_title(task_id, new_title):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tasks
        SET title = ?
        WHERE id = ?
    """, (new_title, task_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated


# Delete task
def delete_task_db(task_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ?
    """, (task_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted


# Get completed and pending task counts
def get_task_statistics():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END)
                AS completed,
            SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END)
                AS pending
        FROM tasks
    """)

    result = dict(cursor.fetchone())

    connection.close()

    return result
