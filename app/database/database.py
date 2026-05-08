import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "piyugo.db")

# ================= INIT DB =================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # USERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            theme TEXT DEFAULT 'light',
            profile_pic TEXT
        )
    """)

    # FAVORITES TABLE (IMPORTANT: ID-based system)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            name TEXT NOT NULL,
            lat REAL,
            lon REAL,
            status TEXT DEFAULT 'active'
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= USERS =================
def create_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (username, password, theme, profile_pic)
            VALUES (?, ?, 'light', NULL)
        """, (username, password))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def check_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM users
        WHERE username=? AND password=?
    """, (username, password))

    result = cursor.fetchone()
    conn.close()

    return result is not None


def get_user(username):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, password, theme, profile_pic
        FROM users
        WHERE username=?
    """, (username,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "username": result[0],
            "password": result[1],
            "theme": result[2],
            "profile_pic": result[3]
        }

    return None


def update_user(username, new_username=None, new_password=None, new_theme=None, new_profile_pic=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if new_username:
        cursor.execute("""
            UPDATE users
            SET username=?
            WHERE username=?
        """, (new_username, username))
        username = new_username

    if new_password:
        cursor.execute("""
            UPDATE users
            SET password=?
            WHERE username=?
        """, (new_password, username))

    if new_theme:
        cursor.execute("""
            UPDATE users
            SET theme=?
            WHERE username=?
        """, (new_theme, username))

    if new_profile_pic:
        cursor.execute("""
            UPDATE users
            SET profile_pic=?
            WHERE username=?
        """, (new_profile_pic, username))

    conn.commit()
    conn.close()

# ================= FAVORITES CRUD =================

# CREATE (no duplicates allowed)
def add_favorite(username, name, lat, lon):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # prevent duplicate active favorites
    cursor.execute("""
        SELECT id FROM favorites
        WHERE username=? AND name=? AND status='active'
    """, (username, name))

    if cursor.fetchone():
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO favorites (username, name, lat, lon, status)
        VALUES (?, ?, ?, ?, 'active')
    """, (username, name, lat, lon))

    conn.commit()
    conn.close()
    return True


# READ (active)
def get_favorites(username):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, lat, lon
        FROM favorites
        WHERE username=? AND status='active'
        ORDER BY id DESC
    """, (username,))

    data = cursor.fetchall()
    conn.close()

    return data


# READ (archived)
def get_archived_favorites(username):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, lat, lon
        FROM favorites
        WHERE username=? AND status='archived'
        ORDER BY id DESC
    """, (username,))

    data = cursor.fetchall()
    conn.close()

    return data


# ARCHIVE (soft delete)
def archive_favorite_by_id(fav_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE favorites
        SET status='archived'
        WHERE id=?
    """, (fav_id,))

    conn.commit()
    conn.close()


# RESTORE from archive
def restore_favorite_by_id(fav_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE favorites
        SET status='active'
        WHERE id=?
    """, (fav_id,))

    conn.commit()
    conn.close()


# DELETE forever (hard delete)
def delete_favorite_by_id(fav_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM favorites
        WHERE id=?
    """, (fav_id,))

    conn.commit()
    conn.close()