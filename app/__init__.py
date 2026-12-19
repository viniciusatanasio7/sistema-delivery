from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def criar_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'chave-secreta-delivery-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///delivery.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from . import models
    from .routes import rotas
    app.register_blueprint(rotas)

    with app.app_context():
        db.create_all()

    return app