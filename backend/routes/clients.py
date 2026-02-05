"""
Routes pour la gestion des clients
"""

from flask import Blueprint, request
from services.analytics_service import analytics_service
from utils import success_response, error_response, handle_errors, paginate_query
from models import Client, get_db_session

clients_bp = Blueprint('clients', __name__, url_prefix='/api/clients')


@clients_bp.route('/', methods=['GET'])
@handle_errors
def get_all_clients():
    """Récupère tous les clients avec pagination et filtres"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    type_client = request.args.get('type', '')
    ville = request.args.get('ville', '')

    session = get_db_session()
    try:
        query = session.query(Client)

        # Filtres
        if search:
            query = query.filter(Client.nom.like(f'%{search}%'))
        if type_client:
            query = query.filter(Client.type == type_client)
        if ville:
            query = query.filter(Client.ville == ville)

        # Pagination
        result = paginate_query(query, page, per_page)
        return success_response(result)
    finally:
        session.close()


@clients_bp.route('/<int:id>', methods=['GET'])
@handle_errors
def get_client_detail(id: int):
    """Récupère les détails d'un client"""
    session = get_db_session()
    try:
        client = session.query(Client).get(id)

        if not client:
            return error_response("Client non trouvé", 404)

        return success_response(client.to_dict())
    finally:
        session.close()


@clients_bp.route('/types', methods=['GET'])
@handle_errors
def get_client_types():
    """Récupère tous les types de clients"""
    session = get_db_session()
    try:
        types = session.query(Client.type).distinct().all()
        result = [t[0] for t in types if t[0] is not None]
        return success_response(result)
    finally:
        session.close()


@clients_bp.route('/villes', methods=['GET'])
@handle_errors
def get_client_villes():
    """Récupère toutes les villes des clients"""
    session = get_db_session()
    try:
        villes = session.query(Client.ville).distinct().all()
        result = sorted([v[0] for v in villes if v[0] is not None])
        return success_response(result)
    finally:
        session.close()


@clients_bp.route('/top-clients', methods=['GET'])
@handle_errors
def get_top_clients():
    """Récupère les meilleurs clients (par CA)"""
    limit = request.args.get('limit', 10, type=int)
    # Pas de filtre de date ici -> tout l'historique
    clients = analytics_service.get_top_clients(limit=limit)
    return success_response(clients)


@clients_bp.route('/rfm-analysis', methods=['GET'])
@handle_errors
def get_rfm_analysis():
    """Analyse RFM des clients (Récence, Fréquence, Montant)"""
    rfm_data = analytics_service.get_client_rfm_analysis()
    return success_response(rfm_data)
