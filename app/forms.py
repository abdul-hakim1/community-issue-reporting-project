import re


def is_strong_password(password):
    if len(password or "") < 8:
        return False
    return bool(
        re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
        and re.search(r"[^A-Za-z0-9]", password)
    )


def required_fields(form, fields):
    errors = []
    for field in fields:
        if not str(form.get(field, "")).strip():
            errors.append(f"{field.replace('_', ' ').title()} is required.")
    return errors


def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions
