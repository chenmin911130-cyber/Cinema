from __future__ import annotations

from database import get_connection, hash_password
from models.staff import Staff


class AuthError(Exception):
    pass


class AuthService:
    def login(self, username: str, password: str) -> Staff:
        username = (username or "").strip()
        if not username or not password:
            raise AuthError("Please enter both username and password.")

        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT * FROM staff WHERE username=? AND active=1",
                (username.lower(),),
            ).fetchone()
            if row is None or row["password_hash"] != hash_password(password):
                raise AuthError("Invalid username or password.")
            return Staff.from_row(row)
        finally:
            conn.close()
