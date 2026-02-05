import os
from datetime import timedelta

class Config:
    """Configuration de base pour l'application Flask"""
    
    # Configuration Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-agri-maroc-2025'
    DEBUG = True
    

    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_USER = os.getenv("MYSQL_USER", "UserAdmin")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "Agri2025")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "agri_maroc")
    
    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # True pour voir les requêtes SQL
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-agri-2025'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # CORS
    CORS_ORIGINS = ['http://localhost:5500', 'http://127.0.0.1:5500']
    
    # ML Configuration
    ML_MODELS_PATH = os.path.join(os.path.dirname(__file__), 'ml_models')
    
    # Data Configuration
    SEED_DATA_SIZE = {
        'produits': 50,
        'clients': 200,
        'regions': 12,  # 12 régions du Maroc
        'ventes': 5000  # 5000 transactions
    }

    # 🔐 JWT
    JWT_SECRET_KEY = "e4ecd6d8e1f59287e22eb4374d46223c"
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"

class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    SQLALCHEMY_ECHO = False

# Configuration par défaut
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}