import sqlite3
import hashlib

def hash_password(password):
    # Simple SHA256 hash (for demo; use bcrypt/argon2 in production)
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

try:
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
    ''')

    users = [
        ('John Doe', 'john@example.com', hash_password('password123')),
        ('Jane Smith', 'jane@example.com', hash_password('secret456')),
        ('Bob Johnson', 'bob@example.com', hash_password('qwerty789'))
    ]

    cursor.executemany("INSERT OR IGNORE INTO users (name, email, password) VALUES (?, ?, ?)", users)

    conn.commit()
    print("Database initialized with sample data")
except Exception as e:
    print(f"Error initializing database: {e}")
finally:
    conn.close()