import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "demo.sqlite3"


SCHEMA = """
DROP TABLE IF EXISTS issue_status_history;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS comments;
DROP TABLE IF EXISTS issue_assignments;
DROP TABLE IF EXISTS issues;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS categories;

CREATE TABLE departments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  contact_email TEXT,
  contact_phone TEXT,
  description TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'citizen',
  department_id INTEGER NULL,
  phone TEXT,
  address TEXT,
  is_active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
);

CREATE TABLE categories (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  description TEXT,
  is_active INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE issues (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  category_id INTEGER NOT NULL,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  location TEXT NOT NULL,
  image_path TEXT,
  priority TEXT NOT NULL DEFAULT 'medium',
  status TEXT NOT NULL DEFAULT 'submitted',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE issue_assignments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  issue_id INTEGER NOT NULL,
  department_id INTEGER NOT NULL,
  assigned_by INTEGER NOT NULL,
  notes TEXT,
  assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at TEXT,
  FOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE,
  FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE,
  FOREIGN KEY (assigned_by) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE comments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  issue_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  comment TEXT NOT NULL,
  visibility TEXT NOT NULL DEFAULT 'public',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  issue_id INTEGER NULL,
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  is_read INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE
);

CREATE TABLE issue_status_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  issue_id INTEGER NOT NULL,
  old_status TEXT,
  new_status TEXT NOT NULL,
  changed_by INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (issue_id) REFERENCES issues(id) ON DELETE CASCADE,
  FOREIGN KEY (changed_by) REFERENCES users(id) ON DELETE CASCADE
);
"""


def seed(connection):
    cur = connection.cursor()
    cur.executescript(SCHEMA)
    cur.executemany(
        "INSERT INTO categories (name, description) VALUES (?, ?)",
        [
            ("Road damage", "Potholes, broken pavements, blocked roads, and damaged bridges."),
            ("Garbage collection", "Missed collection, illegal dumping, and overflowing bins."),
            ("Water problems", "Leaks, shortages, broken pipes, and contamination reports."),
            ("Electricity faults", "Power faults, damaged poles, and exposed wires."),
            ("Security concerns", "Unsafe areas, vandalism, and public safety incidents."),
            ("Street light failures", "Broken, dim, or missing street lights."),
            ("Environmental issues", "Drainage, pollution, flooding, and tree hazards."),
        ],
    )
    cur.executemany(
        "INSERT INTO departments (name, contact_email, contact_phone, description) VALUES (?, ?, ?, ?)",
        [
            ("Roads and Infrastructure", "roads@city.gov", "+256700000001", "Handles roads, bridges, and drainage infrastructure."),
            ("Sanitation Department", "sanitation@city.gov", "+256700000002", "Handles garbage and public sanitation."),
            ("Water Services", "water@city.gov", "+256700000003", "Handles water supply and pipe network issues."),
            ("Electrical Maintenance", "electricity@city.gov", "+256700000004", "Handles electricity and street lighting concerns."),
            ("Public Safety", "security@city.gov", "+256700000005", "Handles security and safety reports."),
            ("Environment Office", "environment@city.gov", "+256700000006", "Handles environmental complaints."),
        ],
    )
    cur.executemany(
        """
        INSERT INTO users (full_name, email, password_hash, role, department_id, phone, address)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            ("System Administrator", "admin@city.gov", "pbkdf2:sha256:260000$adminsalt$125f66f0686e2ec8a4895a6cdf3aa038fb7cdb03c2c059f07bf145d0031bae45", "admin", None, "+256700100100", "City Hall"),
            ("Roads Field Officer", "roads@city.gov", "pbkdf2:sha256:260000$officersalt$4a0d974ae9a4f88a065bd47931bbff37ed4ef76cd6ddff520e22cc78bed38e79", "department", 1, "+256700100200", "Roads Yard"),
            ("Amina Citizen", "citizen@example.com", "pbkdf2:sha256:260000$citizensalt$a167b058b728fac6f04a0a00f8f78a5790e1e719581ca347983f7c36a4683911", "citizen", None, "+256700100300", "Central Ward"),
        ],
    )
    cur.executemany(
        """
        INSERT INTO issues (user_id, category_id, title, description, location, priority, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (3, 1, "Large pothole near market road", "A deep pothole is damaging vehicles and slowing traffic near the central market entrance.", "Central Market Road", "high", "assigned", "2026-05-18 08:30:00"),
            (3, 2, "Overflowing garbage bins", "Garbage has not been collected for several days and the area has a strong smell.", "Kawempe Taxi Stage", "medium", "submitted", "2026-05-19 11:15:00"),
            (3, 6, "Street lights off at junction", "Three street lights are not working, making the junction unsafe at night.", "Nakasero Junction", "urgent", "in_progress", "2026-05-20 19:45:00"),
            (3, 7, "Blocked drainage after rain", "Drainage channel is blocked and water floods nearby shops after rainfall.", "Old Port Bell Road", "high", "resolved", "2026-05-16 14:20:00"),
        ],
    )
    cur.executemany(
        "INSERT INTO issue_assignments (issue_id, department_id, assigned_by, notes, assigned_at) VALUES (?, ?, ?, ?, ?)",
        [
            (1, 1, 1, "Inspect and schedule road repair crew.", "2026-05-18 10:00:00"),
            (3, 4, 1, "Check street lighting circuit and replace faulty bulbs.", "2026-05-20 20:30:00"),
            (4, 6, 1, "Clear drainage and report cause.", "2026-05-16 15:00:00"),
        ],
    )
    cur.executemany(
        "INSERT INTO comments (issue_id, user_id, comment, visibility, created_at) VALUES (?, ?, ?, ?, ?)",
        [
            (1, 2, "Road inspection completed. Repair crew requested.", "public", "2026-05-18 12:00:00"),
            (3, 2, "Forwarded to electrical maintenance for night inspection.", "public", "2026-05-20 21:10:00"),
            (4, 2, "Drainage was cleared and water is flowing normally.", "public", "2026-05-17 09:00:00"),
        ],
    )
    cur.executemany(
        "INSERT INTO issue_status_history (issue_id, old_status, new_status, changed_by, created_at) VALUES (?, ?, ?, ?, ?)",
        [
            (1, None, "submitted", 3, "2026-05-18 08:30:00"),
            (1, "submitted", "assigned", 1, "2026-05-18 10:00:00"),
            (3, None, "submitted", 3, "2026-05-20 19:45:00"),
            (3, "submitted", "in_progress", 1, "2026-05-20 20:30:00"),
            (4, None, "submitted", 3, "2026-05-16 14:20:00"),
            (4, "submitted", "resolved", 2, "2026-05-17 09:00:00"),
        ],
    )
    cur.executemany(
        "INSERT INTO notifications (user_id, issue_id, title, message, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        [
            (3, 1, "Issue assigned", "Your pothole report has been assigned to Roads and Infrastructure.", 0, "2026-05-18 10:00:00"),
            (3, 3, "Department update", "Your street light report is now in progress.", 0, "2026-05-20 20:30:00"),
            (3, 4, "Issue resolved", "Your drainage issue has been resolved.", 1, "2026-05-17 09:00:00"),
        ],
    )
    connection.commit()


def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        seed(connection)
    print(f"SQLite demo database ready: {DB_PATH}")


if __name__ == "__main__":
    main()
