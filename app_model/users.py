"""Password hashing, register, login and the SQL for the users table."""
import sqlite3

import bcrypt

from app_model.models import User


def generate_hash(password):
    """Hash a password with a new random salt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:          # too long, or the stored value is not a bcrypt hash
        return False


def get_user(conn, username):
    return conn.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,)).fetchone()


def get_user_object(conn, username):
    row = get_user(conn, username)
    return User.from_row(row) if row else None


def add_user(conn, username, password_hash):
    conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                 (username, password_hash))
    conn.commit()


def update_role(conn, username, role):
    conn.execute("UPDATE users SET role = ? WHERE username = ?", (role, username))
    conn.commit()


def register_user(conn, username, password):
    """Check the input, then store the new user. Returns (ok, message)."""
    username = username.strip()
    if not username:
        return False, "Please enter a username."
    if len(password) < 8:
        return False, "The password must be at least 8 characters."
    if len(password.encode("utf-8")) > 72:       # bcrypt only reads 72 bytes
        return False, "The password is too long (72 bytes at most)."
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:               # UNIQUE rule broken
        return False, "That username is already taken."
    return True, "Account created. You can now log in."


def login_user(conn, username, password):
    """Returns (ok, message). The message does not reveal which part was wrong."""
    row = get_user(conn, username.strip())
    if row and is_valid_hash(password, row[2]):
        return True, "Logged in."
    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Copy 'username,hash' lines from the old text file. Returns how many were added."""
    if not path.exists():
        return 0
    moved = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split(",")
        if len(parts) >= 2 and not get_user(conn, parts[0]):
            add_user(conn, parts[0], parts[1])
            moved += 1
    return moved
