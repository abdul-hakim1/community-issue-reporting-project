from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import cursor
from app.forms import is_strong_password, required_fields

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if session.get("role") not in roles:
                flash("You are not authorized to access that page.", "danger")
                return redirect(url_for("auth.login"))
            return view(*args, **kwargs)

        return wrapped_view

    return decorator


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        errors = required_fields(request.form, ["full_name", "email", "password"])
        password = request.form.get("password", "")
        if not is_strong_password(password):
            errors.append("Password must have 8+ characters, uppercase, lowercase, number, and symbol.")
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("auth/register.html")

        try:
            with cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash, role, phone, address)
                    VALUES (%s, %s, %s, 'citizen', %s, %s)
                    """,
                    (
                        request.form["full_name"].strip(),
                        request.form["email"].strip().lower(),
                        generate_password_hash(password),
                        request.form.get("phone"),
                        request.form.get("address"),
                    ),
                )
            flash("Account created. Please sign in.", "success")
            return redirect(url_for("auth.login"))
        except Exception:
            flash("Registration failed. The email may already be in use.", "danger")

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with cursor() as cur:
            cur.execute("SELECT * FROM users WHERE email = %s AND is_active = 1", (email,))
            user = cur.fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]
            flash("Welcome back.", "success")
            return redirect(url_for(f"{user['role']}.dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Signed out successfully.", "info")
    return redirect(url_for("index"))
