from getpass import getpass

from werkzeug.security import generate_password_hash


def main():
    password = getpass("Password to hash: ")
    print(generate_password_hash(password))


if __name__ == "__main__":
    main()
