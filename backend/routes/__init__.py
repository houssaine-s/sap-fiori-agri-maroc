"""
Routes de l'application
"""

from routes.dashboard import dashboard_bp
from routes.products import products_bp
from routes.clients import clients_bp
from routes.regions import regions_bp
from routes.predictions import predictions_bp
from routes.ml_routes import ml_bp
from routes.auth import auth_bp

def register_routes(app):
    """Enregistre toutes les routes dans l'application Flask"""
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(clients_bp)
    app.register_blueprint(regions_bp)
    app.register_blueprint(predictions_bp)
    app.register_blueprint(ml_bp)
    app.register_blueprint(auth_bp)

__all__ = [
    'dashboard_bp',
    'products_bp',
    'clients_bp',
    'regions_bp',
    'predictions_bp',
    'register_routes',
    'ml_bp',
    'auth_bp',
]