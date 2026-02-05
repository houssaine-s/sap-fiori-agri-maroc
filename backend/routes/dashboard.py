"""
Routes pour le Dashboard principal
"""

from flask import Blueprint, request
from services.analytics_service import analytics_service
from utils import success_response, handle_errors, validate_date_range

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@dashboard_bp.route('/kpis', methods=['GET'])
@handle_errors
def get_kpis():
    """Récupère les KPIs principaux sur une période donnée"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    kpis = analytics_service.get_kpis(start, end)
    return success_response(kpis)


@dashboard_bp.route('/top-products', methods=['GET'])
@handle_errors
def get_top_products():
    """Récupère les produits les plus vendus sur une période"""
    limit = request.args.get('limit', 10, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    products = analytics_service.get_top_products(limit, start, end)
    return success_response(products)


@dashboard_bp.route('/top-clients', methods=['GET'])
@handle_errors
def get_top_clients():
    """Récupère les meilleurs clients sur une période"""
    limit = request.args.get('limit', 10, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    clients = analytics_service.get_top_clients(limit, start, end)
    return success_response(clients)


@dashboard_bp.route('/sales-by-region', methods=['GET'])
@handle_errors
def get_sales_by_region():
    """Récupère les ventes par région"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    regions = analytics_service.get_sales_by_region(start, end)
    return success_response(regions)


@dashboard_bp.route('/sales-by-category', methods=['GET'])
@handle_errors
def get_sales_by_category():
    """Récupère les ventes par catégorie de produit"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    categories = analytics_service.get_sales_by_category(start, end)
    return success_response(categories)


@dashboard_bp.route('/sales-evolution', methods=['GET'])
@handle_errors
def get_sales_evolution():
    """Récupère l'évolution des ventes (day/week/month/year)"""
    period = request.args.get('period', 'month')  # day, week, month, year
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    evolution = analytics_service.get_sales_evolution(period, start, end)
    return success_response(evolution)
