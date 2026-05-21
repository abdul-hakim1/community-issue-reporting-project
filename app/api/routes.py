from flask import Blueprint, jsonify, request, session

from app.auth.routes import login_required
from app.db import cursor

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/issues")
@login_required
def issues():
    params = []
    sql = """
        SELECT i.id, i.title, i.status, i.location, c.name category, i.created_at
        FROM issues i JOIN categories c ON i.category_id = c.id
        WHERE 1=1
    """
    if session.get("role") == "citizen":
        sql += " AND i.user_id=%s"
        params.append(session["user_id"])
    status = request.args.get("status")
    if status:
        sql += " AND i.status=%s"
        params.append(status)
    with cursor() as cur:
        cur.execute(sql, tuple(params))
        records = cur.fetchall()
    return jsonify(records)


@api_bp.route("/analytics/status")
@login_required
def status_analytics():
    with cursor() as cur:
        cur.execute("SELECT status, COUNT(*) total FROM issues GROUP BY status")
        records = cur.fetchall()
    return jsonify(records)


@api_bp.route("/notifications/read", methods=["POST"])
@login_required
def mark_notifications_read():
    with cursor() as cur:
        cur.execute("UPDATE notifications SET is_read=1 WHERE user_id=%s", (session["user_id"],))
    return jsonify({"ok": True})
