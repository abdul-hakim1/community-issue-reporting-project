from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.auth.routes import login_required, roles_required
from app.db import cursor

department_bp = Blueprint("department", __name__, url_prefix="/department")


def officer_department_id():
    with cursor() as cur:
        cur.execute("SELECT department_id FROM users WHERE id=%s", (session["user_id"],))
        user = cur.fetchone()
    return user["department_id"] if user else None


@department_bp.route("/dashboard")
@login_required
@roles_required("department")
def dashboard():
    department_id = officer_department_id()
    with cursor() as cur:
        cur.execute(
            """
            SELECT i.*, c.name category_name
            FROM issue_assignments a
            JOIN issues i ON a.issue_id = i.id
            JOIN categories c ON i.category_id = c.id
            WHERE a.department_id = %s
            ORDER BY a.assigned_at DESC
            """,
            (department_id,),
        )
        issues = cur.fetchall()
    return render_template("department/dashboard.html", issues=issues)


@department_bp.route("/issues/<int:issue_id>", methods=["GET", "POST"])
@login_required
@roles_required("department")
def issue_detail(issue_id):
    department_id = officer_department_id()
    if request.method == "POST":
        new_status = request.form.get("status")
        comment = request.form.get("comment", "").strip()
        with cursor() as cur:
            cur.execute("SELECT status, user_id FROM issues WHERE id=%s", (issue_id,))
            issue = cur.fetchone()
            if comment:
                cur.execute(
                    "INSERT INTO comments (issue_id, user_id, comment, visibility) VALUES (%s, %s, %s, 'public')",
                    (issue_id, session["user_id"], comment),
                )
            if new_status and new_status != issue["status"]:
                cur.execute("UPDATE issues SET status=%s WHERE id=%s", (new_status, issue_id))
                cur.execute(
                    "INSERT INTO issue_status_history (issue_id, old_status, new_status, changed_by) VALUES (%s, %s, %s, %s)",
                    (issue_id, issue["status"], new_status, session["user_id"]),
                )
                cur.execute(
                    "INSERT INTO notifications (user_id, issue_id, title, message) VALUES (%s, %s, %s, %s)",
                    (issue["user_id"], issue_id, "Department update", f"Your issue was updated to {new_status}."),
                )
        flash("Progress updated.", "success")
        return redirect(url_for("department.issue_detail", issue_id=issue_id))

    with cursor() as cur:
        cur.execute(
            """
            SELECT i.*, c.name category_name
            FROM issue_assignments a
            JOIN issues i ON a.issue_id = i.id
            JOIN categories c ON i.category_id = c.id
            WHERE i.id = %s AND a.department_id = %s
            """,
            (issue_id, department_id),
        )
        issue = cur.fetchone()
        cur.execute(
            """
            SELECT c.*, u.full_name FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.issue_id=%s ORDER BY c.created_at
            """,
            (issue_id,),
        )
        comments = cur.fetchall()
        cur.execute("SELECT * FROM issue_status_history WHERE issue_id=%s ORDER BY created_at", (issue_id,))
        history = cur.fetchall()
    return render_template("department/issue_detail.html", issue=issue, comments=comments, history=history)
