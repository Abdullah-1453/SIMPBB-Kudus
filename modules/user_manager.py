import sqlite3
import os
import bcrypt
import secrets

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'users.db')

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password BLOB NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # Check if remember_token column exists, if not, add it
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'remember_token' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN remember_token TEXT")
    
    conn.close()

def add_user(username, password, role):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        hashed_password = hash_password(password)
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (username, hashed_password, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def delete_user(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()
    return cursor.rowcount > 0

def verify_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT password, role FROM users WHERE username = ?", (username,))
    result = cursor.fetchone()
    conn.close()

    if result:
        stored_hashed_password, user_role = result
        if bcrypt.checkpw(password.encode('utf-8'), stored_hashed_password):
            return user_role
    return None

def get_user_role(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = ?", (username,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def get_all_operators():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM users WHERE role = 'operator'")
    operators = [row[0] for row in cursor.fetchall()]
    conn.close()
    return operators

def create_remember_token(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    token = secrets.token_hex(16)
    cursor.execute("UPDATE users SET remember_token = ? WHERE username = ?", (token, username))
    conn.commit()
    conn.close()
    return token

def verify_remember_token(token):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT username, role FROM users WHERE remember_token = ?", (token,))
    result = cursor.fetchone()
    conn.close()
    return result

def clear_remember_token(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET remember_token = NULL WHERE username = ?", (username,))
    conn.commit()
    conn.close()

def has_users():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

init_db()

# Add a default admin user if no users exist
if not has_users():
    add_user("Administrator", "AdminPBBKudus2025", "admin")