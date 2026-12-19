from functools import wraps

from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect
from django.utils.crypto import constant_time_compare


def verify_pass(plain, stored):
    """Equivalent of verify_pass() in config.php.

    Handles: Django hashes (new users), PHP password_hash() bcrypt ($2y$)
    hashes (users created by the old PHP site), and legacy plain text.
    """
    if not stored:
        return False
    if stored.startswith(("pbkdf2_", "argon2", "bcrypt")):
        return check_password(plain, stored)
    if stored.startswith(("$2y$", "$2a$", "$2b$")):
        try:
            import bcrypt  # pip install bcrypt
            return bcrypt.checkpw(plain.encode(), ("$2b$" + stored[4:]).encode())
        except Exception:
            return False
    return constant_time_compare(plain, stored)


def admin_required(view):
    """admin_lock.php"""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("admin_login"):
            return redirect("login")  # add ?role=admin if you like
        return view(request, *args, **kwargs)
    return wrapper


def user_required(view):
    """u_lock.php (no SQL injection this time - session value is not put in SQL)"""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("user_login"):
            return redirect("login")
        return view(request, *args, **kwargs)
    return wrapper
