import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "careerai.sqlite"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  headline TEXT NOT NULL DEFAULT 'Job seeker',
  education TEXT NOT NULL DEFAULT '',
  skills TEXT NOT NULL DEFAULT '',
  experience TEXT NOT NULL DEFAULT '',
  interests TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS password_resets (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  alerts INTEGER NOT NULL DEFAULT 1,
  status_email INTEGER NOT NULL DEFAULT 1,
  digest INTEGER NOT NULL DEFAULT 0,
  visible INTEGER NOT NULL DEFAULT 1,
  ai_use INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY,
  company TEXT NOT NULL,
  title TEXT NOT NULL,
  salary TEXT NOT NULL,
  min_lpa INTEGER NOT NULL,
  location TEXT NOT NULL,
  type TEXT NOT NULL,
  level TEXT NOT NULL,
  skills TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS applications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  job_id INTEGER NOT NULL REFERENCES jobs(id),
  status TEXT NOT NULL,
  applied_on TEXT NOT NULL,
  UNIQUE(user_id, job_id)
);

CREATE TABLE IF NOT EXISTS saved_jobs (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  job_id INTEGER NOT NULL REFERENCES jobs(id),
  PRIMARY KEY (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS resumes (
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  filename TEXT NOT NULL,
  text TEXT NOT NULL,
  analysis TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
"""

JOBS = [
    (1, "Nimbus Labs", "Python Backend Developer", "₹8–12 LPA", 8, "Hyderabad", "Full-time", "Junior", '["Python","Flask","SQL"]'),
    (2, "Finlytics", "Data Analyst Intern", "₹25k/month", 3, "Remote", "Internship", "Fresher", '["SQL","Excel","Power BI"]'),
    (3, "Kiteworks AI", "Machine Learning Engineer", "₹14–20 LPA", 14, "Bengaluru", "Full-time", "Mid", '["Python","TensorFlow","MLOps"]'),
    (4, "Brightpath", "Frontend Developer", "₹6–10 LPA", 6, "Vijayawada", "Full-time", "Junior", '["JavaScript","React","CSS"]'),
    (5, "CloudNest", "DevOps Engineer", "₹12–18 LPA", 12, "Remote", "Remote", "Mid", '["Docker","AWS","CI/CD"]'),
    (6, "EduSpark", "QA Engineer (Part-time)", "₹30k/month", 3, "Chennai", "Part-time", "Junior", '["Selenium","Testing","Python"]'),
]


def init_db():
    with connect() as db:
        db.executescript(SCHEMA)
        count = db.execute("SELECT COUNT(*) AS n FROM jobs").fetchone()["n"]
        if count == 0:
            db.executemany(
                """INSERT INTO jobs (id, company, title, salary, min_lpa, location, type, level, skills)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                JOBS,
            )


@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
