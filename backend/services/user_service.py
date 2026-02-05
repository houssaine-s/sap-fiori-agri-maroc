from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from werkzeug.security import generate_password_hash
from typing import Optional, List

# 👉 Separate SQLite DB for users (simple and independent)
DATABASE_URL = "sqlite:///users.db"

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(120), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="Manager")  # Admin | Analysis | Manager


# --------- Service class --------- #

class UserService:
    def __init__(self):
        Base.metadata.create_all(bind=engine)

    # --- helpers ---

    def _get_session(self) -> Session:
        return SessionLocal()

    # --- queries ---

    def get_by_username_or_email(self, identifier: str) -> Optional[User]:
        """
        Find user by username OR email.
        """
        db = self._get_session()
        try:
            return (
                db.query(User)
                .filter((User.username == identifier) | (User.email == identifier))
                .first()
            )
        finally:
            db.close()

    def get_by_id(self, user_id: int) -> Optional[User]:
        db = self._get_session()
        try:
            return db.query(User).get(user_id)
        finally:
            db.close()

    def list_users(self) -> List[User]:
        db = self._get_session()
        try:
            return db.query(User).order_by(User.id.asc()).all()
        finally:
            db.close()

    # --- mutations ---

    def create_user(self, username: str, email: Optional[str], password: str, role: str) -> User:
        """
        Create new user with hashed password. Raises ValueError if username/email exist.
        """
        role = role.capitalize()
        if role not in ["Admin", "Analysis", "Manager"]:
            raise ValueError("Invalid role. Allowed: Admin, Analysis, Manager")

        db = self._get_session()
        try:
            # Check uniqueness
            if db.query(User).filter(User.username == username).first():
                raise ValueError("Username already exists")
            if email and db.query(User).filter(User.email == email).first():
                raise ValueError("Email already exists")

            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                role=role,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        finally:
            db.close()

    def update_user(self, user_id: int, email: Optional[str] = None,
                    role: Optional[str] = None, password: Optional[str] = None) -> Optional[User]:
        db = self._get_session()
        try:
            user = db.query(User).get(user_id)
            if not user:
                return None

            if email is not None:
                user.email = email

            if role is not None:
                role = role.capitalize()
                if role not in ["Admin", "Analysis", "Manager"]:
                    raise ValueError("Invalid role")
                user.role = role

            if password:
                user.password_hash = generate_password_hash(password)

            db.commit()
            db.refresh(user)
            return user
        finally:
            db.close()

    def delete_user(self, user_id: int) -> bool:
        db = self._get_session()
        try:
            user = db.query(User).get(user_id)
            if not user:
                return False
            db.delete(user)
            db.commit()
            return True
        finally:
            db.close()

    # --- default admin ---

    def ensure_default_admin(self) -> None:
        """
        Create admin / admin123 if there is no Admin user yet.
        """
        db = self._get_session()
        try:
            existing_admin = db.query(User).filter(User.role == "Admin").first()
            if existing_admin:
                return
            # create default admin
            admin = User(
                username="admin",
                email="admin@example.com",
                password_hash=generate_password_hash("admin123"),
                role="Admin",
            )
            db.add(admin)
            db.commit()
        finally:
            db.close()


# Global singleton
user_service = UserService()
