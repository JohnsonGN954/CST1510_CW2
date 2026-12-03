import bcrypt
from pathlib import Path
import sqlite3

PATH = Path(__file__).parent/"DATA"/"users.txt"

DB_PATH = Path(__file__).parent/"DATA"/"users.db"

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    binary_password = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(binary_password, salt)
    return hashed.decode('utf-8')

def is_valid_hash(password: str, hashed: str) -> bool:
    """Check if a password matches the hashed password."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def login_user(conn, username: str, password: str) -> bool:
    if PATH.exists():
        with open(PATH, "r") as file:
            for line in file:
                stored_username, stored_hash = line.strip().split(":")
                if stored_username == username:
                    return is_valid_hash(password, stored_hash)

    return False







def connect_database(PATH=DB_PATH):
    """Connect to the SQLite database."""
    conn = sqlite3.connect(PATH)
    return conn

def create_user_table(conn):
    """Create the users table if it doesn't exist."""
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                      (id INTEGER PRIMARY KEY AUTOINCREMENT,
                       username TEXT UNIQUE,
                       password_hash TEXT)''')
    conn.commit()

    def add_user(conn, username: str, password_hash: str):
        conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
        conn.commit()


    def register_user(conn, username: str, password: str):
        hash = hash_password(password)
        add_user(conn, username, hash)

def get_all_users(conn, username: str):
    users = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchall()
    return users

if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    password_hash = hash_password("your_password_here")
    #add_user(conn, "your_username_here", password_hash)

