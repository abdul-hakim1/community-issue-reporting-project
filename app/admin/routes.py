from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

from app.auth.routes import login_required, roles_required
from app.db import cursor
from app.forms import is_strong_password, required_fields

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@login_required
@roles_required("admin")
def dashboard():
    with cursor() as cur:
        cur.execute("SELECT COUNT(*) total FROM users")
        user_count = cur.fetchone()["total"]
        cur.execute("SELECT COUNT(*) total FROM issues")
        issue_count = cur.fetchone()["total"]
        cur.execute("SELECT COUNT(*) total FROM issues WHERE status='resolved'")
        resolved_count = cur.fetchone()["total"]
        cur.execute("SELECT status, COUNT(*) total FROM issues GROUP BY status")
        status_stats = cur.fetchall()
        cur.execute(
            """
            SELECT c.name, COUNT(i.id) total
            FROM categories c LEFT JOIN issues i ON c.id = i.category_id
            GROUP BY c.id, c.name ORDER BY total DESC
            """
        )
        category_stats = cur.fetchall()
    return render_template(
        "admin/dashboard.html",
        user_count=user_count,
        issue_count=issue_count,
        resolved_count=resolved_count,
        status_stats=status_stats,
        category_stats=category_stats,
    )


@admin_bp.route("/issues")
@login_required
@roles_required("admin")
def issues():
    search = request.args.get("search", "")
    status = request.args.get("status", "")
    params = []
    sql = """
        SELECT i.*, c.name category_name, u.full_name reporter_name
        FROM issues i
        JOIN categories c ON i.category_id = c.id
        JOIN users u ON i.user_id = u.id
        WHERE 1=1
    """
    if search:
        sql += " AND (i.title LIKE %s OR i.location LIKE %s OR u.full_name LIKE %s)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if status:
        sql += " AND i.status = %s"
        params.append(status)
    sql += " ORDER BY i.created_at DESC"
    with cursor() as cur:
        cur.execute(sql, tuple(params))
        records = cur.fetchall()
    return render_template("admin/issues.html", issues=records, search=search, status=status)


@admin_bp.route("/issues/<int:issue_id>/assign", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def assign_issue(issue_id):
    with cursor() as cur:
        cur.execute("SELECT * FROM departments ORDER BY name")
        departments = cur.fetchall()
        cur.execute("SELECT * FROM issues WHERE id=%s", (issue_id,))
        issue = cur.fetchone()
    if request.method == "POST":
        department_id = request.form["department_id"]
        with cursor() as cur:
            cur.execute("SELECT status FROM issues WHERE id=%s", (issue_id,))
            current_issue = cur.fetchone()
            cur.execute(
                """
                INSERT INTO issue_assignments (issue_id, department_id, assigned_by, notes)
                VALUES (%s, %s, %s, %s)
                """,
                (issue_id, department_id, session["user_id"], request.form.get("notes")),
            )
            cur.execute("UPDATE issues SET status='assigned' WHERE id=%s", (issue_id,))
            cur.execute(
                "INSERT INTO issue_status_history (issue_id, old_status, new_status, changed_by) VALUES (%s, %s, 'assigned', %s)",
                (issue_id, current_issue["status"], session["user_id"]),
            )
        flash("Issue assigned successfully.", "success")
        return redirect(url_for("admin.issues"))
    return render_template("admin/assign_issue.html", issue=issue, departments=departments)


@admin_bp.route("/issues/<int:issue_id>/status", methods=["POST"])
@login_required
@roles_required("admin")
def update_status(issue_id):
    new_status = request.form["status"]
    with cursor() as cur:
        cur.execute("SELECT status, user_id FROM issues WHERE id=%s", (issue_id,))
        issue = cur.fetchone()
        cur.execute("UPDATE issues SET status=%s WHERE id=%s", (new_status, issue_id))
        cur.execute(
            "INSERT INTO issue_status_history (issue_id, old_status, new_status, changed_by) VALUES (%s, %s, %s, %s)",
            (issue_id, issue["status"], new_status, session["user_id"]),
        )
        cur.execute(
            "INSERT INTO notifications (user_id, issue_id, title, message) VALUES (%s, %s, %s, %s)",
            (issue["user_id"], issue_id, "Issue status updated", f"Your issue is now {new_status}."),
        )
    flash("Status updated.", "success")
    return redirect(url_for("admin.issues"))


@admin_bp.route("/issues/<int:issue_id>/delete", methods=["POST"])
@login_required
@roles_required("admin")
def delete_issue(issue_id):
    with cursor() as cur:
        cur.execute("DELETE FROM issues WHERE id=%s", (issue_id,))
    flash("Issue deleted.", "info")
    return redirect(url_for("admin.issues"))


@admin_bp.route("/users", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def users():
    with cursor() as cur:
        cur.execute("SELECT * FROM departments ORDER BY name")
        departments = cur.fetchall()
    if request.method == "POST":
        errors = required_fields(request.form, ["full_name", "email", "role", "password"])
        if not is_strong_password(request.form.get("password", "")):
            errors.append("Password does not meet complexity requirements.")
        if errors:
            for error in errors:
                flash(error, "danger")
        else:
            with cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash, role, department_id, phone, address)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        request.form["full_name"],
                        request.form["email"].lower(),
                        generate_password_hash(request.form["password"]),
                        request.form["role"],
                        request.form.get("department_id") or None,
                        request.form.get("phone"),
                        request.form.get("address"),
                    ),
                )
            flash("User created.", "success")
    with cursor() as cur:
        cur.execute("SELECT * FROM users ORDER BY created_at DESC")
        records = cur.fetchall()
    return render_template("admin/users.html", users=records, departments=departments)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@roles_required("admin")
def toggle_user(user_id):
    with cursor() as cur:
        cur.execute("UPDATE users SET is_active = NOT is_active WHERE id=%s", (user_id,))
    flash("User status updated.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/categories", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def categories():
    if request.method == "POST":
        with cursor() as cur:
            cur.execute("INSERT INTO categories (name, description) VALUES (%s, %s)", (request.form["name"], request.form.get("description")))
        flash("Category added.", "success")
    with cursor() as cur:
        cur.execute("SELECT * FROM categories ORDER BY name")
        records = cur.fetchall()
    return render_template("admin/categories.html", categories=records)


@admin_bp.route("/departments", methods=["GET", "POST"])
@login_required
@roles_required("admin")
def departments():
    if request.method == "POST":
        with cursor() as cur:
            cur.execute(
                "INSERT INTO departments (name, contact_email, contact_phone, description) VALUES (%s, %s, %s, %s)",
                (request.form["name"], request.form.get("contact_email"), request.form.get("contact_phone"), request.form.get("description")),
            )
        flash("Department added.", "success")
    with cursor() as cur:
        cur.execute("SELECT * FROM departments ORDER BY name")
        records = cur.fetchall()
    return render_template("admin/departments.html", departments=records)


@admin_bp.route("/reports")
@login_required
@roles_required("admin")
def reports():
    with cursor() as cur:
        cur.execute(
            """
            SELECT c.name category, i.status, COUNT(*) total
            FROM issues i JOIN categories c ON i.category_id = c.id
            GROUP BY c.name, i.status ORDER BY c.name
            """
        )
        records = cur.fetchall()
    return render_template("admin/reports.html", reports=records)
