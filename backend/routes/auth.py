from flask import Blueprint, request
from werkzeug.security import check_password_hash
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
    verify_jwt_in_request
)
from functools import wraps

from services.data_service import data_service, User
from utils import success_response, error_response, handle_errors

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# ---------- Role helper ----------

def role_required(required_role: str):
    """
    Decorator to restrict an endpoint to a given role.
    Example: @role_required("Admin")
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if role != required_role:
                return error_response("Insufficient permissions", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# ---------- Auth endpoints ----------

@auth_bp.route("/login", methods=["POST"])
@handle_errors
def login():
    """
    Body JSON: { "login": "...", "password": "..." }
    login = username OR email
    """
    data = request.get_json() or {}
    login_value = data.get("login")
    password = data.get("password")

    if not login_value or not password:
        return error_response("login and password are required", 400)

    user = data_service.get_user_by_username_or_email(login_value)
    if not user:
        return error_response("Invalid credentials", 401)

    if not check_password_hash(user.password_hash, password):
        return error_response("Invalid credentials", 401)

    # Put role in additional claims, and user id as identity
    additional_claims = {"role": user.role}
    access_token = create_access_token(identity=user.id, additional_claims=additional_claims)

    return success_response({
        "access_token": access_token,
        "user": user.to_dict()
    })


@auth_bp.route("/me", methods=["GET"])
@handle_errors
@jwt_required()
def me():
    """
    Return current user info from DB
    """
    current_user_id = get_jwt_identity()
    user = data_service.get_user_by_id(current_user_id)
    if not user:
        return error_response("User not found", 404)
    return success_response(user.to_dict())


# ---------- Admin: user management ----------

@auth_bp.route("/users", methods=["GET"])
@handle_errors
@role_required("Admin")
def list_users():
    """
    List all users (Admin only)
    """
    users = data_service.list_users()
    return success_response([u.to_dict() for u in users])


@auth_bp.route("/users", methods=["POST"])
@handle_errors
@role_required("Admin")
def create_user():
    """
    Create a new user (Admin only)
    Body JSON: { "username", "email", "password", "role" }
    role in ["Admin", "Analysis", "Manager"]
    """
    data = request.get_json() or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "Manager")

    if not username or not email or not password:
        return error_response("username, email and password are required", 400)

    if role not in ["Admin", "Analysis", "Manager"]:
        return error_response("Invalid role", 400)

    # Check uniqueness
    existing = data_service.get_user_by_username_or_email(username) \
        or data_service.get_user_by_username_or_email(email)
    if existing:
        return error_response("User with same username or email already exists", 400)

    user = data_service.create_user(username=username, email=email, password=password, role=role)
    return success_response(user.to_dict(), status_code=201)


@auth_bp.route("/users/<int:user_id>", methods=["PUT"])
@handle_errors
@role_required("Admin")
def update_user(user_id):
    """
    Update a user (Admin only)
    Body JSON (all optional): { "username", "email", "password", "role" }
    """
    data = request.get_json() or {}

    role = data.get("role")
    if role is not None and role not in ["Admin", "Analysis", "Manager"]:
        return error_response("Invalid role", 400)

    user = data_service.update_user(
        user_id,
        username=data.get("username"),
        email=data.get("email"),
        password=data.get("password"),
        role=role
    )
    if not user:
        return error_response("User not found", 404)

    return success_response(user.to_dict())


@auth_bp.route("/users/<int:user_id>", methods=["DELETE"])
@handle_errors
@role_required("Admin")
def delete_user(user_id):
    """
    Delete a user (Admin only)
    """
    ok = data_service.delete_user(user_id)
    if not ok:
        return error_response("User not found", 404)
    return success_response({"deleted": True})