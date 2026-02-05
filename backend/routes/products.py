"""
Routes pour la gestion des produits
"""

from flask import Blueprint, request
from services.data_service import data_service
from services.analytics_service import analytics_service
from utils import success_response, error_response, handle_errors, paginate_query
from models import Produit, get_db_session

products_bp = Blueprint('products', __name__, url_prefix='/api/products')


@products_bp.route('/', methods=['GET'])
@handle_errors
def get_all_products():
    """Récupère tous les produits avec pagination et recherche"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    categorie = request.args.get('categorie', '')

    session = get_db_session()
    try:
        query = session.query(Produit)

        # Filtres
        if search:
            query = query.filter(Produit.nom.like(f'%{search}%'))
        if categorie:
            query = query.filter(Produit.categorie == categorie)

        result = paginate_query(query, page, per_page)
        return success_response(result)
    finally:
        session.close()


@products_bp.route('/<int:id>', methods=['GET'])
@handle_errors
def get_product_detail(id: int):
    """Récupère les détails d'un produit"""
    session = get_db_session()
    try:
        produit = session.query(Produit).get(id)
        if not produit:
            return error_response("Produit non trouvé", 404)
        return success_response(produit.to_dict())
    finally:
        session.close()


@products_bp.route('/categories', methods=['GET'])
@handle_errors
def get_categories():
    """Récupère toutes les catégories de produits"""
    session = get_db_session()
    try:
        categories = session.query(Produit.categorie).distinct().all()
        result = [c[0] for c in categories if c[0] is not None]
        return success_response(result)
    finally:
        session.close()


@products_bp.route('/top-selling', methods=['GET'])
@handle_errors
def get_top_selling():
    """Récupère les produits les plus vendus (par CA)"""
    limit = request.args.get('limit', 10, type=int)
    products = analytics_service.get_top_products(limit=limit)
    return success_response(products)


@products_bp.route('/sold-together', methods=['GET'])
@handle_errors
def get_products_sold_together():
    """Analyse des produits vendus ensemble (Market Basket)"""
    min_support = request.args.get('min_support', 0.02, type=float)
    pairs = data_service.get_products_sold_together(min_support=min_support)
    return success_response(pairs)
