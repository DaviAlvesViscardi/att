import os
from datetime import timedelta

class Config:
    """Configurações base da aplicação"""

    # Chave secreta para JWT e sessões
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Configuração do banco de dados
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///social_network.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Configuração JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    # Configurações de postagem
    MAX_POST_LENGTH = 280
    FEED_PAGE_SIZE = 20
