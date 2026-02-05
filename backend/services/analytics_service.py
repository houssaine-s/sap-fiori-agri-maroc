"""
Service pour les analyses et KPIs
"""

from sqlalchemy import func, desc, extract
from models import Vente, Produit, Client, Region, get_db_session
from datetime import datetime, timedelta, date
import pandas as pd


class AnalyticsService:
    """Service pour calculer les KPIs et analyses"""

    def __init__(self):
        pass

    @property
    def session(self):
        """Retourne une nouvelle session à chaque appel"""
        return get_db_session()

    def get_kpis(self, start_date=None, end_date=None):
        """Calcule les KPIs principaux"""
        session = self.session
        try:
            query = session.query(Vente)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            # Chiffre d'affaires total
            ca_total = query.with_entities(func.sum(Vente.montant_total)).scalar() or 0

            # Nombre de ventes
            nb_ventes = query.count()

            # Nombre de clients uniques
            nb_clients = query.with_entities(
                func.count(func.distinct(Vente.client_id))
            ).scalar() or 0

            # Panier moyen
            panier_moyen = ca_total / nb_ventes if nb_ventes > 0 else 0

            # Croissance vs période précédente
            if start_date and end_date:
                duration = (end_date - start_date).days or 1
                prev_start = start_date - timedelta(days=duration)
                prev_end = start_date - timedelta(days=1)

                prev_query = session.query(Vente).filter(
                    Vente.date >= prev_start,
                    Vente.date <= prev_end
                )

                ca_prev = prev_query.with_entities(
                    func.sum(Vente.montant_total)
                ).scalar() or 0

                growth = ((ca_total - ca_prev) / ca_prev * 100) if ca_prev > 0 else 0
            else:
                growth = 0

            return {
                'ca_total': round(ca_total, 2),
                'nb_ventes': nb_ventes,
                'nb_clients': nb_clients,
                'panier_moyen': round(panier_moyen, 2),
                'growth': round(growth, 2)
            }
        finally:
            session.close()

    def get_top_products(self, limit=10, start_date=None, end_date=None):
        """Retourne les produits les plus vendus"""
        session = self.session
        try:
            query = session.query(
                Produit.nom,
                Produit.categorie,
                func.sum(Vente.quantite).label('quantite_totale'),
                func.sum(Vente.montant_total).label('ca_total'),
                func.count(Vente.id).label('nb_ventes')
            ).join(Vente, Produit.id == Vente.produit_id)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = (
                query.group_by(Produit.id)
                .order_by(desc('ca_total'))
                .limit(limit)
                .all()
            )

            return [{
                'nom': r.nom,
                'categorie': r.categorie,
                'quantite_totale': float(r.quantite_totale),
                'ca_total': round(r.ca_total, 2),
                'nb_ventes': r.nb_ventes
            } for r in results]
        finally:
            session.close()

    def get_top_clients(self, limit=10, start_date=None, end_date=None):
        """Retourne les meilleurs clients"""
        session = self.session
        try:
            query = session.query(
                Client.nom,
                Client.type,
                Client.ville,
                func.sum(Vente.montant_total).label('ca_total'),
                func.count(Vente.id).label('nb_achats')
            ).join(Vente, Client.id == Vente.client_id)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = (
                query.group_by(Client.id)
                .order_by(desc('ca_total'))
                .limit(limit)
                .all()
            )

            return [{
                'nom': r.nom,
                'type': r.type,
                'ville': r.ville,
                'ca_total': round(r.ca_total, 2),
                'nb_achats': r.nb_achats
            } for r in results]
        finally:
            session.close()

    def get_sales_by_region(self, start_date=None, end_date=None):
        """Retourne les ventes par région"""
        session = self.session
        try:
            query = session.query(
                Region.nom,
                Region.code,
                Region.latitude,
                Region.longitude,
                func.sum(Vente.montant_total).label('ca_total'),
                func.count(Vente.id).label('nb_ventes')
            ).join(Vente, Region.id == Vente.region_id)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = (
                query.group_by(Region.id)
                .order_by(desc('ca_total'))
                .all()
            )

            return [{
                'nom': r.nom,
                'code': r.code,
                'latitude': r.latitude,
                'longitude': r.longitude,
                'ca_total': round(r.ca_total, 2),
                'nb_ventes': r.nb_ventes
            } for r in results]
        finally:
            session.close()

    def get_sales_by_category(self, start_date=None, end_date=None):
        """Retourne les ventes par catégorie de produits"""
        session = self.session
        try:
            query = session.query(
                Produit.categorie,
                func.sum(Vente.montant_total).label('ca_total'),
                func.sum(Vente.quantite).label('quantite_totale')
            ).join(Vente, Produit.id == Vente.produit_id)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = (
                query.group_by(Produit.categorie)
                .order_by(desc('ca_total'))
                .all()
            )

            return [{
                'categorie': r.categorie,
                'ca_total': round(r.ca_total, 2),
                'quantite_totale': float(r.quantite_totale)
            } for r in results]
        finally:
            session.close()

    def get_sales_evolution(self, period='month', start_date=None, end_date=None):
        """Retourne l'évolution des ventes dans le temps"""
        session = self.session
        try:
            # Choix de l'agrégation temporelle
            if period == 'day':
                period_expr = func.date(Vente.date)
            elif period == 'week':
                # année-semaine
                period_expr = func.date_format(Vente.date, '%Y-%u')
            elif period == 'month':
                period_expr = func.date_format(Vente.date, '%Y-%m')
            else:  # year
                period_expr = extract('year', Vente.date)

            labelled_period = period_expr.label('periode')

            query = session.query(
                labelled_period,
                func.sum(Vente.montant_total).label('ca'),
                func.count(Vente.id).label('nb_ventes')
            )

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = (
                query.group_by(labelled_period)
                .order_by(labelled_period)
                .all()
            )

            return [{
                'periode': str(r.periode),
                'ca': round(r.ca, 2),
                'nb_ventes': r.nb_ventes
            } for r in results]
        finally:
            session.close()

    def get_client_rfm_analysis(self):
        """Segmentation RFM des clients (Récence, Fréquence, Montant)"""
        session = self.session
        try:
            today = date.today()

            rfm_query = session.query(
                Client.id,
                Client.nom,
                Client.type,
                func.max(Vente.date).label('last_purchase'),
                func.count(Vente.id).label('frequency'),
                func.sum(Vente.montant_total).label('monetary')
            ).join(Vente, Client.id == Vente.client_id) \
             .group_by(Client.id)

            results = rfm_query.all()

            rfm_data = []
            for r in results:
                recency = (today - r.last_purchase).days
                rfm_data.append({
                    'client_id': r.id,
                    'client_nom': r.nom,
                    'client_type': r.type,
                    'recency': recency,
                    'frequency': r.frequency,
                    'monetary': round(r.monetary, 2)
                })

            df = pd.DataFrame(rfm_data)
            if len(df) == 0:
                return []

            # Quartiles + scores
            df['R_score'] = pd.qcut(df['recency'], q=4, labels=[4, 3, 2, 1], duplicates='drop')
            df['F_score'] = pd.qcut(df['frequency'], q=4, labels=[1, 2, 3, 4], duplicates='drop')
            df['M_score'] = pd.qcut(df['monetary'], q=4, labels=[1, 2, 3, 4], duplicates='drop')

            df['RFM_score'] = df['R_score'].astype(str) + df['F_score'].astype(str) + df['M_score'].astype(str)

            def segment_client(row):
                score = int(row['R_score']) + int(row['F_score']) + int(row['M_score'])
                if score >= 10:
                    return 'Champions'
                elif score >= 8:
                    return 'Fidèles'
                elif score >= 6:
                    return 'Potentiels'
                elif score >= 4:
                    return 'À risque'
                else:
                    return 'Perdus'

            df['segment'] = df.apply(segment_client, axis=1)

            return df.to_dict(orient='records')
        finally:
            session.close()


# Instance globale
analytics_service = AnalyticsService()
