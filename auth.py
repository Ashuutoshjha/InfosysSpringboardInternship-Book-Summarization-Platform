import bcrypt
from db import get_connection
from utils import is_strong_password

# 🔐 Admin special passcode
ADMIN_PASSCODE = "INFOSYS_ADMIN_2026"


def register_user(
    username,
    password,
    role="user",
    admin_passcode=None,
    full_name=None,
    age=None,
    country=None,
    email=None,
    phone=None
):
    # ---- Admin passcode validation ----
    if role == "admin":
        if admin_passcode != ADMIN_PASSCODE:
            return False, "Invalid admin passcode"

    # ---- Password strength check ----
    if not is_strong_password(password):
        return False, "Password does not meet security requirements"

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            """
            INSERT INTO users
            (username, password_hash, role, full_name, age, country, email, phone)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                username,
                password_hash,
                role,
                full_name,
                age,
                country,
                email,
                phone
            )
        )
        conn.commit()

    except Exception:
        return False, "Username already exists"

    finally:
        cur.close()
        conn.close()

    return True, "User registered successfully"


def login_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT password_hash FROM users WHERE username=%s",
        (username,)
    )
    result = cur.fetchone()

    cur.close()
    conn.close()

    if result and bcrypt.checkpw(password.encode(), result[0].encode()):
        return True
    return False


def get_user_role(username):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT role FROM users WHERE username=%s",
        (username,)
    )
    result = cur.fetchone()

    cur.close()
    conn.close()

    if result:
        return result[0]
    return "user"
from db import get_connection

def change_password(username, old_password, new_password):
    conn = get_connection()
    cur = conn.cursor()

    # Verify old password
    cur.execute(
        "SELECT password FROM users WHERE username = %s",
        (username,)
    )
    result = cur.fetchone()

    if not result or result[0] != old_password:
        cur.close()
        conn.close()
        return False, "Old password is incorrect"

    # Update password
    cur.execute(
        "UPDATE users SET password = %s WHERE username = %s",
        (new_password, username)
    )
    conn.commit()

    cur.close()
    conn.close()
    return True, "Password changed successfully"
