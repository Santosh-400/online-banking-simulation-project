# app/auth.py
from flask import Blueprint, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import create_access_token
import bcrypt

from .db import SessionLocal
from .models import User

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.post("/register")
def register():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return {"error": "email and password required"}, 400

    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    with SessionLocal() as s:
        try:
            s.add(User(email=email, password_hash=pw_hash))
            s.commit()
        except IntegrityError:
            s.rollback()
            return {"error": "email already registered"}, 409

    return {"message": "registered"}, 201

@bp.post("/login")
def login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return {"error": "email and password required"}, 400

    with SessionLocal() as s:
        user = s.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
            return {"error": "invalid credentials"}, 401

        # identity must be a string; include role as an extra claim
        token = create_access_token(
            identity=str(user.id),
            additional_claims={"email": user.email, "role": user.role}
        )
        return {"access_token": token}, 200

