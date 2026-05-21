import os
import secrets

from flask import Flask, abort, render_template, request, session
from werkzeug.exceptions import HTTPException

from app import db
from app.config import Config


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    db.init_app(app)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    @app.before_request
    def csrf_protect():
        if request.method == "POST" and not request.path.startswith("/api/"):
            token = session.get("_csrf_token")
            if not token or token != request.form.get("_csrf_token"):
                abort(400, description="Invalid form security token.")

    @app.context_processor
    def inject_csrf_token():
        def csrf_token():
            token = session.get("_csrf_token")
            if not token:
                token = secrets.token_urlsafe(32)
                session["_csrf_token"] = token
            return token

        return {"csrf_token": csrf_token}

    from app.auth.routes import auth_bp
    from app.citizen.routes import citizen_bp
    from app.admin.routes import admin_bp
    from app.department.routes import department_bp
    from app.api.routes import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(citizen_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(department_bp)
    app.register_blueprint(api_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(Exception)
    def handle_error(error):
        if isinstance(error, HTTPException):
            return render_template("errors/error.html", error=error), error.code
        app.logger.exception("Unhandled application error")
        return render_template("errors/error.html", error=error), 500

    return app
