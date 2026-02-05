"""
Services pour l'application
"""

from services.data_service import data_service, DataService
from services.analytics_service import analytics_service, AnalyticsService
from services.ml_service import ml_service, MLService

__all__ = [
    'data_service',
    'DataService',
    'analytics_service',
    'AnalyticsService',
    'ml_service',
    'MLService'
]