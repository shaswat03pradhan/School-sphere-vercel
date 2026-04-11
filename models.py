import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'schoolsphere.db')

def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Create all tables if they don't exist."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student', 'teacher')),
            avatar_color TEXT DEFAULT '#8B5CF6',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            image_url TEXT,
            club_id INTEGER,
            is_flagged INTEGER DEFAULT 0,
            flag_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (club_id) REFERENCES clubs(id)
        );

        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            is_flagged INTEGER DEFAULT 0,
            flag_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS clubs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            icon TEXT DEFAULT 'group',
            color TEXT DEFAULT '#8B5CF6',
            created_by INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS club_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            club_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            role TEXT DEFAULT 'member' CHECK(role IN ('member', 'admin')),
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (club_id) REFERENCES clubs(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(club_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            event_date TEXT NOT NULL,
            event_time TEXT,
            location TEXT,
            category TEXT DEFAULT 'general' CHECK(category IN ('academic', 'club', 'social', 'general')),
            created_by INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(post_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS doubts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL CHECK(subject IN ('maths', 'chemistry', 'physics', 'english')),
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            is_resolved INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS doubt_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doubt_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            is_best_answer INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (doubt_id) REFERENCES doubts(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    ''')

    conn.commit()

    # Migrate: add category column to events if it doesn't exist yet
    cols = [row[1] for row in cursor.execute("PRAGMA table_info(events)").fetchall()]
    if 'category' not in cols:
        cursor.execute("ALTER TABLE events ADD COLUMN category TEXT DEFAULT 'general'")
        conn.commit()

    # Seed some default clubs if none exist
    existing = cursor.execute("SELECT COUNT(*) FROM clubs").fetchone()[0]
    if existing == 0:
        seed_clubs(conn)

    conn.close()


def seed_clubs(conn):
    """Seed default clubs for the demo."""
    cursor = conn.cursor()
    # Create a system user for seeding
    from werkzeug.security import generate_password_hash
    cursor.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        ("Admin", "admin@schoolsphere.edu", generate_password_hash("admin123"), "teacher")
    )
    conn.commit()
    admin_id = cursor.execute("SELECT id FROM users WHERE email = ?", ("admin@schoolsphere.edu",)).fetchone()[0]

    clubs = [
        ("Coding Club", "Build apps, solve algorithms, and learn programming together.", "code", "#8B5CF6"),
        ("Art Collective", "Express yourself through painting, digital art, and creative workshops.", "palette", "#F472B6"),
        ("Robotics Society", "Building the future, one circuit at a time.", "precision_manufacturing", "#FBBF24"),
        ("Debate Team", "Master the art of persuasion and compete in tournaments.", "gavel", "#34D399"),
        ("Science Explorers", "Conduct experiments and explore the wonders of science.", "biotech", "#EF4444"),
    ]
    for name, desc, icon, color in clubs:
        cursor.execute(
            "INSERT INTO clubs (name, description, icon, color, created_by) VALUES (?, ?, ?, ?, ?)",
            (name, desc, icon, color, admin_id)
        )
    conn.commit()
