import os
from datetime import datetime

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from app.auth.routes import login_required, roles_required
from app.db import cursor
from app.forms import allowed_file, is_strong_password, required_fields

citizen_bp = Blueprint("citizen", __name__, url_prefix="/citizen")


@citizen_bp.route("/dashboard")
@login_required
@roles_required("citizen")
def dashboard():
    user_id = session["user_id"]
    with cursor() as cur:
        cur.execute("SELECT status, COUNT(*) total FROM issues WHERE user_id = %s GROUP BY status", (user_id,))
        stats = cur.fetchall()
        cur.execute(
            """
            SELECT i.*, c.name category_name
            FROM issues i JOIN categories c ON i.category_id = c.id
            WHERE i.user_id = %s
            ORDER BY i.created_at DESC
            LIMIT 6
            """,
            (user_id,),
        )
        recent_issues = cur.fetchall()
        cur.execute(
            "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 5",
            (user_id,),
        )
        notifications = cur.fetchall()
    return render_template("citizen/dashboard.html", stats=stats, recent_issues=recent_issues, notifications=notifications)


@citizen_bp.route("/issues")
@login_required
@roles_required("citizen")
def issues():
    status = request.args.get("status", "")
    params = [session["user_id"]]
    sql = """
        SELECT i.*, c.name category_name
        FROM issues i JOIN categories c ON i.category_id = c.id
        WHERE i.user_id = %s
    """
    if status:
        sql += " AND i.status = %s"
        params.append(status)
    sql += " ORDER BY i.created_at DESC"
    with cursor() as cur:
        cur.execute(sql, tuple(params))
        records = cur.fetchall()
    return render_template("citizen/issues.html", issues=records, status=status)


@citizen_bp.route("/issues/new", methods=["GET", "POST"])
@login_required
@roles_required("citizen")
def new_issue():
    with cursor() as cur:
        cur.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY name")
        categories = cur.fetchall()

    if request.method == "POST":
        errors = required_fields(request.form, ["title", "description", "category_id", "location"])
        evidence = request.files.get("image")
        image_path = None
        if evidence and evidence.filename:
            if not allowed_file(evidence.filename, current_app.config["ALLOWED_EXTENSIONS"]):
                errors.append("Unsupported image type.")
            else:
                filename = secure_filename(f"{datetime.utcnow().timestamp()}_{evidence.filename}")
                destination = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
                evidence.save(destination)
                image_path = f"uploads/{filename}"
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("citizen/new_issue.html", categories=categories)

        with cursor() as cur:
            cur.execute(
                """
                INSERT INTO issues (user_id, category_id, title, description, location, image_path)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    session["user_id"],
                    request.form["category_id"],
                    request.form["title"].strip(),
                    request.form["description"].strip(),
                    request.form["location"].strip(),
                    image_path,
                ),
            )
        flash("Issue submitted successfully.", "success")
        return redirect(url_for("citizen.issues"))
    return render_template("citizen/new_issue.html", categories=categories)


@citizen_bp.route("/issues/<int:issue_id>")
@login_required
@roles_required("citizen")
def issue_detail(issue_id):
    with cursor() as cur:
        cur.execute(
            """
            SELECT i.*, c.name category_name
            FROM issues i JOIN categories c ON i.category_id = c.id
            WHERE i.id = %s AND i.user_id = %s
            """,
            (issue_id, session["user_id"]),
        )
        issue = cur.fetchone()
        cur.execute(
            """
            SELECT c.*, u.full_name FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.issue_id = %s ORDER BY c.created_at
            """,
            (issue_id,),
        )
        comments = cur.fetchall()
        cur.execute("SELECT * FROM issue_status_history WHERE issue_id = %s ORDER BY created_at", (issue_id,))
        history = cur.fetchall()
    return render_template("shared/issue_detail.html", issue=issue, comments=comments, history=history)


@citizen_bp.route("/profile", methods=["GET", "POST"])
@login_required
@roles_required("citizen")
def profile():
    if request.method == "POST":
        password = request.form.get("password", "")
        with cursor() as cur:
            if password:
                if not is_strong_password(password):
                    flash("New password is not strong enough.", "danger")
                    return redirect(url_for("citizen.profile"))
                cur.execute(
                    "UPDATE users SET full_name=%s, phone=%s, address=%s, password_hash=%s WHERE id=%s",
                    (
                        request.form["full_name"],
                        request.form.get("phone"),
                        request.form.get("address"),
                        generate_password_hash(password),
                        session["user_id"],
                    ),
                )
            else:
                cur.execute(
                    "UPDATE users SET full_name=%s, phone=%s, address=%s WHERE id=%s",
                    (request.form["full_name"], request.form.get("phone"), request.form.get("address"), session["user_id"]),
                )
        session["full_name"] = request.form["full_name"]
        flash("Profile updated.", "success")
    with cursor() as cur:
        cur.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
        user = cur.fetchone()
    return render_template("citizen/profile.html", user=user)
