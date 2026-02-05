"""
Application Flask principale - Agri Maroc
Système d'aide à la décision pour l'analyse des ventes agricoles
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from models.database import db
from models import get_db_session
from routes import register_routes
from flask_jwt_extended import JWTManager
import os

jwt = JWTManager() 

def create_app(config_name='development'):
    """Factory pour créer l'application Flask"""
    
    app = Flask(__name__)
    
    # Configuration
    app.config.from_object(config[config_name])

    # init JWT
    jwt.init_app(app)
    
    # CORS - Autoriser les requêtes depuis le frontend
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Initialiser la base de données
    db.init_app(app)
    
    # Enregistrer les routes
    register_routes(app)
    
    # Route de base pour tester l'API
    @app.route('/')
    def index():
        return jsonify({
            'success': True,
            'message': 'Bienvenue sur l\'API Agri Maroc',
            'version': '1.0.0',
            'endpoints': {
                'dashboard': '/api/dashboard',
                'products': '/api/products',
                'clients': '/api/clients',
                'regions': '/api/regions',
                'predictions': '/api/predictions',
                'auth': '/api/auth'
            }
        })
    
    # Route de santé (health check)
    # @app.route('/health')
    # def health():
    #     return jsonify({
    #         'status': 'healthy',
    #         'database': 'connected'
    #     })
    @app.route('/health')
    def health():
        try:
            session = get_db_session()
            session.execute("SELECT 1")
            session.close()
            db_status = 'connected'
        except Exception:
            db_status = 'error'
        return jsonify({
            'status': 'healthy',
            'database': db_status
        })
    
    # Gestion des erreurs 404
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Route non trouvée',
            'status': 404
        }), 404
    
    # Gestion des erreurs 500
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'error': 'Erreur interne du serveur',
            'status': 500
        }), 500
    
    return app

# Créer l'application
app = create_app()

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 Démarrage de l'API Agri Maroc")
    print("=" * 70)
    print(f"📍 URL: http://localhost:5000")
    print(f"🗄️  Base de données: {app.config['MYSQL_DATABASE']}")
    print(f"🌐 CORS activé pour: {app.config['CORS_ORIGINS']}")
    print("=" * 70)
    
    # Lancer le serveur
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )