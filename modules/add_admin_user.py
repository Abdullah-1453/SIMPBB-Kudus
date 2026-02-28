import random
import string
import sqlite3
import bcrypt
import os

DB_FILE = os.path.join(os.path.dirname(__file__), 'users.db')
USERNAME = 'administrator'
ROLE = 'admin'
PASSWORD_LENGTH = 16

def init_db():
    """Initializes the database and table if they don't exist."""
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
    conn.close()

def create_admin_user():
    """Creates the admin user, initializing the DB first."""
    init_db() # Ensure the table exists

    alphabet = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(random.choice(alphabet) for i in range(PASSWORD_LENGTH))
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = ?", (USERNAME,))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (USERNAME, hashed_password, ROLE))
        conn.commit()
        print("Pengguna '{}' berhasil dibuat.".format(USERNAME))
        print("Kata Sandi: {}".format(password))

    except sqlite3.Error as e:
        print("Galat basis data: {}".format(e))
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    create_admin_user()