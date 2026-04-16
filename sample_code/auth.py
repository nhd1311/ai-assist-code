"""
Sample code với các lỗi cố ý để test hệ thống AI review.
"""
import sqlite3
import hashlib


SECRET_KEY = "my_super_secret_key_12345"   # Hardcoded secret


def get_user(email: str):
    """Lấy user từ DB — có lỗ hổng SQL Injection."""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE email = '{email}'"  # SQL Injection!
    cursor.execute(query)
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "email": row[1], "password": row[2], "role": row[3]}
    return None


def login(email: str, password: str):
    """Đăng nhập — dùng MD5 (yếu), thiếu rate limiting."""
    user = get_user(email)
    if not user:
        return {"error": "User not found", "db": "sqlite:///users.db"}  # Lộ thông tin DB

    password_hash = hashlib.md5(password.encode()).hexdigest()  # MD5 = CRITICAL
    if user["password"] != password_hash:
        return {"error": "Invalid password"}

    token = f"{user['id']}:{SECRET_KEY}"  # Token dễ giả mạo
    return {"token": token}


def get_all_users():
    """Lấy tất cả users — thiếu phân quyền, thiếu pagination."""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")  # Không pagination, load tất cả
    rows = cursor.fetchall()
    conn.close()
    return rows  # Trả cả password hash


def register(email: str, password: str):
    """Đăng ký — password yêu cầu 8 ký tự nhưng code check 6."""
    if len(password) < 6:  # Spec yêu cầu 8!
        return {"error": "Too short"}

    # Không check email unique
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    pw_hash = hashlib.md5(password.encode()).hexdigest()
    cursor.execute("INSERT INTO users VALUES (?, ?, ?)", (email, pw_hash, "user"))
    conn.commit()
    conn.close()
    return {"ok": True}


def search_users(name: str):
    """Tìm user — O(n²) không cần thiết."""
    all_users = get_all_users()
    results = []
    for user in all_users:
        for char in name:          # Nested loop vô nghĩa = O(n*m)
            if char.lower() in str(user).lower():
                results.append(user)
                break
    return results
