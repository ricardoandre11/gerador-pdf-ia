import os
from flask import Flask
from flask_cors import CORS
from datetime import timedelta
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

OUTPUT_DIR = '/home/ricardo/Documentos/Top-Head/CAF-IntelliLearn-BackEnd/app/~/Documentos/Top-Head/CAF-IntelliLearn-BackEnd/output'
os.makedirs(OUTPUT_DIR, exist_ok=True)

db = SQLAlchemy()  
login_manager = LoginManager()
sio = SocketIO()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'caf-intellilearn-backend'
    app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=7)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

    from app import models
    db.init_app(app)
    login_manager.init_app(app)
    sio.init_app(app, cors_allowed_origins="*")  

    login_manager.login_view = 'login_page'
    CORS(app)

    with app.app_context():
        db.create_all()

    from app.routes import user_routes, chat_routes, chat_bot_routes, pdf_routes, compiler_routes
    app.register_blueprint(user_routes.user_bp)
    app.register_blueprint(chat_routes.chat_bp)
    app.register_blueprint(chat_bot_routes.chat_bot_bp)
    app.register_blueprint(pdf_routes.pdf_bp)
    app.register_blueprint(compiler_routes.compiler_bp)

    return app