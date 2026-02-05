"""
Fonctions utilitaires pour l'application
"""

from functools import wraps
from flask import jsonify, request
from datetime import datetime, date
import pandas as pd

def json_response(data=None, message=None, status=200, error=False):
    """Formate une réponse JSON standardisée"""
    response = {
        'success': not error,
        'status': status
    }
    
    if message:
        response['message'] = message
    
    if data is not None:
        response['data'] = data
    
    return jsonify(response), status

def error_response(message, status=400):
    """Formate une réponse d'erreur"""
    return json_response(message=message, status=status, error=True)

def success_response(data=None, message=None):
    """Formate une réponse de succès"""
    return json_response(data=data, message=message, status=200)

def validate_date_range(start_date, end_date):
    """Valide et parse les dates"""
    try:
        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
        else:
            start = None
        
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        else:
            end = date.today()
        
        return start, end
    except ValueError:
        return None, None

def paginate_query(query, page=1, per_page=20):
    """Pagine une requête SQLAlchemy"""
    try:
        page = int(page) if page else 1
        per_page = int(per_page) if per_page else 20
        per_page = min(per_page, 100)  # Max 100 items par page
        
        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            'items': [item.to_dict() for item in items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        }
    except Exception as e:
        return None

def handle_errors(f):
    """Décorateur pour gérer les erreurs"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return error_response(f"Erreur serveur : {str(e)}", status=500)
    return decorated_function

def df_to_json(df):
    """Convertit un DataFrame Pandas en JSON"""
    return df.to_dict(orient='records')

def format_currency(amount):
    """Formate un montant en dirhams"""
    return f"{amount:,.2f} DH"

def calculate_growth(current, previous):
    """Calcule le taux de croissance"""
    if previous == 0:
        return 0
    return round(((current - previous) / previous) * 100, 2)