from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt

# Inicializar extensões
db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()

def create_app(config_class='app.config.Config'):
    """Factory para criar a aplicação Flask"""

    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inicializar extensões com a app
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)

    # Registrar blueprints/rotas
    from app.routes import api
    app.register_blueprint(api)

    # Criar tabelas do banco de dados
    with app.app_context():
        db.create_all()

    return app
