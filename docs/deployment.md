# Deployment Guide

## Local Deployment

1. Install Python 3.11+ and MySQL 8+.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Create the database by running `database/schema.sql`.
5. Seed base categories, departments, and demo users with `database/seed.sql`.
6. Copy `.env.example` to `.env` and update database credentials plus `SECRET_KEY`.
7. Start the app with `python run.py`.

## Production Notes

- Use Gunicorn or uWSGI behind Nginx or Apache.
- Set `FLASK_ENV=production`.
- Store uploads outside source control and back them up.
- Use HTTPS and secure cookies.
- Rotate the seeded passwords immediately.
- Use a dedicated MySQL user with least privilege.

## Cloud Hosting Checklist

The project is ready for a Python web host that supports Flask and MySQL.

Required production files:

- `wsgi.py` exposes the Flask app as `app`.
- `Procfile` starts the site with `gunicorn wsgi:app`.
- `runtime.txt` requests Python 3.12 for hosts that support runtime files.

Set these environment variables on the host:

```text
FLASK_ENV=production
SECRET_KEY=<generate-a-long-random-secret>
DB_DRIVER=mysql
MYSQL_HOST=<database-host>
MYSQL_PORT=3306
MYSQL_USER=<database-user>
MYSQL_PASSWORD=<database-password>
MYSQL_DATABASE=community_issue_reporting
UPLOAD_FOLDER=app/static/uploads
MAX_CONTENT_LENGTH=5242880
```

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
gunicorn wsgi:app
```

Database setup:

1. Create a MySQL database named `community_issue_reporting`.
2. Run `database/schema.sql`.
3. Run `database/seed.sql`.
4. Log in with the seeded accounts once, then change their passwords.

If your host does not provide MySQL, use a managed MySQL service and copy its host, user, password, port, and database name into the environment variables above.
