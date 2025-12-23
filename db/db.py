import sqlite3
from datetime import datetime

DB_NAME = "auth.db"


# ------------------------
# CONEXIÓN
# ------------------------

def get_db():
    return sqlite3.connect(DB_NAME)


# ------------------------
# TABLA OTP
# ------------------------

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS verificaciones_email (
        email TEXT PRIMARY KEY,
        codigo TEXT NOT NULL,
        expira TEXT NOT NULL,
        intentos INTEGER NOT NULL
    )
    """)

    conn.commit()
    conn.close()


def save_verification(email: str, codigo: str, expira: str, intentos: int):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO verificaciones_email (email, codigo, expira, intentos)
    VALUES (?, ?, ?, ?)
    """, (email, codigo, expira, intentos))

    conn.commit()
    conn.close()


def get_verification(email: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT codigo, expira, intentos
    FROM verificaciones_email
    WHERE email = ?
    """, (email,))

    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "codigo": row[0],
            "expira": row[1],
            "intentos": row[2]
        }

    return None


def increment_attempts(email: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE verificaciones_email
    SET intentos = intentos + 1
    WHERE email = ?
    """, (email,))

    conn.commit()
    conn.close()


def delete_verification(email: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM verificaciones_email
    WHERE email = ?
    """, (email,))

    conn.commit()
    conn.close()


# ------------------------
# TABLA CLIENTES VERIFICADOS
# ------------------------

def init_verified_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes_verificados (
        email TEXT PRIMARY KEY,
        verificado_en TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


def save_verified_email(email: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR IGNORE INTO clientes_verificados (email, verificado_en)
    VALUES (?, ?)
    """, (email, datetime.now().isoformat()))

    conn.commit()
    conn.close()


def is_email_verified(email: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT email
    FROM clientes_verificados
    WHERE email = ?
    """, (email,))

    exists = cursor.fetchone() is not None
    conn.close()

    return exists
