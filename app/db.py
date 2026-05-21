from contextlib import contextmanager
import sqlite3

import mysql.connector
from flask import current_app, g


class SQLiteCursor:
    def __init__(self, connection):
        self.connection = connection
        self.cursor = connection.cursor()

    def execute(self, sql, params=None):
        if params is None:
            params = ()
        self.cursor.execute(sql.replace("%s", "?"), params)

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.cursor.close()


def get_connection():
    if "db" not in g:
        if current_app.config.get("DB_DRIVER") == "sqlite":
            connection = sqlite3.connect(current_app.config["SQLITE_DATABASE"])
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            g.db = connection
        else:
            g.db = mysql.connector.connect(
                host=current_app.config["MYSQL_HOST"],
                port=current_app.config["MYSQL_PORT"],
                user=current_app.config["MYSQL_USER"],
                password=current_app.config["MYSQL_PASSWORD"],
                database=current_app.config["MYSQL_DATABASE"],
                autocommit=False,
            )
    return g.db


@contextmanager
def cursor(dictionary=True):
    conn = get_connection()
    if current_app.config.get("DB_DRIVER") == "sqlite":
        cur = SQLiteCursor(conn)
    else:
        cur = conn.cursor(dictionary=dictionary)
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)
