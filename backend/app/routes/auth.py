from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import User
from app.schemas import LoginRequest, RegisterRequest

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    try:
        body = RegisterRequest.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors()}), 400

    if User.query.filter_by(email=body.email).first():
        return jsonify({"error": "Email already registered"}), 409

    if User.query.filter_by(username=body.username).first():
        return jsonify({"error": "Username already taken"}), 409

    user = User(username=body.username, email=body.email)
    user.set_password(body.password)

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Registration failed due to a conflict"}), 409

    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 201


@auth_bp.post("/login")
def login():
    try:
        body = LoginRequest.model_validate(request.get_json(silent=True) or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "detail": e.errors()}), 400

    user = User.query.filter_by(email=body.email).first()

    # Deliberate: same error for unknown email vs wrong password (no enumeration)
    if not user or not user.check_password(body.password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 200