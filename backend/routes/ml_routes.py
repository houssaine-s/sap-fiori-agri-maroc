"""
Routes pour les fonctionnalités de Machine Learning (prédictions, anomalies, saisonnalité)
"""

from flask import Blueprint, request
from services.ml_service import ml_service
from utils import success_response, error_response, handle_errors

ml_bp = Blueprint("ml", __name__, url_prefix="/api/ml")


@ml_bp.route("/sales-forecast", methods=["GET"])
@handle_errors
def sales_forecast():
    """Prévision du CA pour les prochains jours"""
    days = request.args.get("days", 30, type=int)
    result = ml_service.forecast_sales(days)
    if "error" in result:
        return error_response(result["error"])
    return success_response(result)


@ml_bp.route("/anomalies", methods=["GET"])
@handle_errors
def anomalies():
    """Détection des anomalies sur les ventes des X derniers jours"""
    days = request.args.get("days", 90, type=int)
    result = ml_service.detect_anomalies(days)
    if "error" in result:
        return error_response(result["error"])
    return success_response(result)


@ml_bp.route("/seasonality", methods=["GET"])
@handle_errors
def seasonality():
    """Analyse de la saisonnalité (mensuelle, trimestrielle)"""
    result = ml_service.analyze_seasonality()
    if "error" in result:
        return error_response(result["error"])
    return success_response(result)
