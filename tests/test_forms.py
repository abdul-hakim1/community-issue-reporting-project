from app.forms import allowed_file, is_strong_password


def test_password_strength_rules():
    assert is_strong_password("Strong@123")
    assert not is_strong_password("weak")
    assert not is_strong_password("NoSymbol123")


def test_allowed_file():
    allowed = {"png", "jpg"}
    assert allowed_file("evidence.png", allowed)
    assert not allowed_file("script.exe", allowed)
