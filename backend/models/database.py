from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
import pymysql
from flask import g

# Base pour les modèles SQLAlchemy
Base = declarative_base()

class Database:
    """Gestionnaire de connexion à la base de données"""
    
    def __init__(self, app=None):
        self.engine = None
        self.Session = None
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialise la connexion avec Flask"""
        database_uri = app.config['SQLALCHEMY_DATABASE_URI']
        
        # Créer l'engine SQLAlchemy
        self.engine = create_engine(
            database_uri,
            pool_pre_ping=True,  # Vérifie la connexion avant utilisation
            pool_recycle=3600,   # Recycle les connexions après 1h
            echo=app.config.get('SQLALCHEMY_ECHO', False)
        )
        
        # Créer une session factory
        self.Session = scoped_session(sessionmaker(bind=self.engine))
        
        # Enregistrer le teardown pour fermer les sessions
        @app.teardown_appcontext
        def shutdown_session(exception=None):
            self.Session.remove()
    
    def create_all(self):
        """Crée toutes les tables"""
        Base.metadata.create_all(self.engine)
    
    def drop_all(self):
        """Supprime toutes les tables"""
        Base.metadata.drop_all(self.engine)
    
    def get_session(self):
        """Retourne la session courante"""
        if self.Session is None:
            raise RuntimeError("Database not initialized. Call init_app first.")
        return self.Session()

# Instance globale
db = Database()

def get_db_session():
    """Fonction helper pour obtenir une session"""
    return db.Session()