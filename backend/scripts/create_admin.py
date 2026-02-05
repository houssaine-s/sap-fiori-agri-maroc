import os
import sys

# 👇 Add backend root to sys.path so "services" can be imported
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ROOT = os.path.dirname(CURRENT_DIR)  # one level up
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app import create_app
from services.data_service import data_service


def main():
    username = "admin"
    email = "admin@example.com"
    password = "admin123"
    role = "Admin"

    app = create_app()
    with app.app_context():
        # Check if already exists
        existing = data_service.get_user_by_username_or_email(username) \
            or data_service.get_user_by_username_or_email(email)

        if existing:
            print(f"User already exists: id={existing.id}, username={existing.username}, role={existing.role}")
            return

        user = data_service.create_user(username=username, email=email, password=password, role=role)
        print(f"✅ Admin created: id={user.id}, username={user.username}, email={user.email}, role={user.role}")


if __name__ == "__main__":
    main()