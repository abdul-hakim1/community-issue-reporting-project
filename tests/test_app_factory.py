from app import create_app


class TestConfig:
    SECRET_KEY = "test"
    TESTING = True
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_USER = "root"
    MYSQL_PASSWORD = ""
    MYSQL_DATABASE = "community_issue_reporting"
    UPLOAD_FOLDER = "app/static/uploads"
    MAX_CONTENT_LENGTH = 1024
    ALLOWED_EXTENSIONS = {"png"}


def test_index_loads_without_database():
    app = create_app(TestConfig)
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Community Issue Reporting System" in response.data
