"""
Routes pour la gestion des régions
"""

from flask import Blueprint, request
from services.analytics_service import analytics_service
from utils import success_response, error_response, handle_errors, validate_date_range
from models import Region, get_db_session

regions_bp = Blueprint('regions', __name__, url_prefix='/api/regions')


@regions_bp.route('/', methods=['GET'])
@handle_errors
def get_all_regions():
    """Récupère toutes les régions"""
    session = get_db_session()
    try:
        regions = session.query(Region).all()
        result = [r.to_dict() for r in regions]
        return success_response(result)
    finally:
        session.close()


@regions_bp.route('/<int:id>', methods=['GET'])
@handle_errors
def get_region_detail(id: int):
    """Récupère les détails d'une région"""
    session = get_db_session()
    try:
        region = session.query(Region).get(id)
        if not region:
            return error_response("Région non trouvée", 404)
        return success_response(region.to_dict())
    finally:
        session.close()


@regions_bp.route('/sales', methods=['GET'])
@handle_errors
def get_sales_by_region():
    """Récupère les ventes par région"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)
    regions = analytics_service.get_sales_by_region(start, end)
    return success_response(regions)


@regions_bp.route('/map-data', methods=['GET'])
@handle_errors
def get_map_data():
    """Récupère les données pour la carte géographique (GeoJSON)"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    start, end = validate_date_range(start_date, end_date)

    regions = analytics_service.get_sales_by_region(start, end)

    # Format GeoJSON pour les cartes
    features = []
    for r in regions:
        if r.get('latitude') is not None and r.get('longitude') is not None:
            features.append({
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [r['longitude'], r['latitude']]
                },
                'properties': {
                    'nom': r['nom'],
                    'code': r['code'],
                    'ca_total': r['ca_total'],
                    'nb_ventes': r['nb_ventes']
                }
            })

    geojson = {
        'type': 'FeatureCollection',
        'features': features
    }

    return success_response(geojson)
