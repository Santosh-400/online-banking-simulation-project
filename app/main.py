# app/main.py
import os
from flask import Flask, render_template
from flask_jwt_extended import JWTManager
from app.auth import bp as auth_bp
from datetime import timedelta
from app.accounts import bp as accounts_bp   # <-- add this

from dotenv import load_dotenv

def create_app():
    load_dotenv()
    app = Flask(__name__)

    # JWT secret (comes from .env)
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-secret")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
    JWTManager(app)

    # Register blueprints
    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(accounts_bp)

    @app.get("/health")
    def health():
        return {"status": "ok"}
    
    @app.get("/")
    def home():
        return render_template("index.html")
    


    return app

app = create_app()
