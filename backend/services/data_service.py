"""
Service pour la gestion et l'extraction des données
"""

from sqlalchemy import func, desc, or_
from models import Produit, Client, Region, Vente, User, get_db_session
import pandas as pd
from collections import defaultdict
from werkzeug.security import generate_password_hash

class DataService:
    """Service pour extraire et manipuler les données"""

    def __init__(self):
        pass

    @property
    def session(self):
        """Retourne une nouvelle session à chaque appel"""
        return get_db_session()

    def get_ventes_dataframe(self, start_date=None, end_date=None):
        """Récupère les ventes sous forme de DataFrame"""
        session = self.session
        try:
            query = session.query(Vente)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            ventes = query.all()

            data = [{
                'id': v.id,
                'date': v.date,
                'produit_id': v.produit_id,
                'client_id': v.client_id,
                'region_id': v.region_id,
                'quantite': v.quantite,
                'prix_unitaire': v.prix_unitaire,
                'montant_total': v.montant_total,
                'transaction_id': v.transaction_id
            } for v in ventes]

            return pd.DataFrame(data)
        finally:
            session.close()

    def get_ventes_with_details(self, start_date=None, end_date=None):
        """Récupère les ventes avec les détails (produit, client, région)"""
        session = self.session
        try:
            query = session.query(
                Vente,
                Produit.nom.label('produit_nom'),
                Produit.categorie.label('produit_categorie'),
                Client.nom.label('client_nom'),
                Client.type.label('client_type'),
                Region.nom.label('region_nom')
            ).join(Produit, Vente.produit_id == Produit.id) \
             .join(Client, Vente.client_id == Client.id) \
             .join(Region, Vente.region_id == Region.id)

            if start_date:
                query = query.filter(Vente.date >= start_date)
            if end_date:
                query = query.filter(Vente.date <= end_date)

            results = query.all()

            data = []
            for r in results:
                vente = r[0]
                data.append({
                    'id': vente.id,
                    'date': vente.date.isoformat(),
                    'produit_nom': r.produit_nom,
                    'produit_categorie': r.produit_categorie,
                    'client_nom': r.client_nom,
                    'client_type': r.client_type,
                    'region_nom': r.region_nom,
                    'quantite': vente.quantite,
                    'prix_unitaire': vente.prix_unitaire,
                    'montant_total': vente.montant_total,
                    'transaction_id': vente.transaction_id
                })

            return pd.DataFrame(data)
        finally:
            session.close()

    def get_products_sold_together(self, min_support=0.02):
        """Analyse les produits vendus ensemble (Market Basket Analysis)"""
        session = self.session
        try:
            transactions = session.query(
                Vente.transaction_id,
                Produit.nom
            ).join(Produit, Vente.produit_id == Produit.id) \
             .filter(Vente.transaction_id.isnot(None)) \
             .all()

            baskets = defaultdict(list)
            for trans_id, produit in transactions:
                baskets[trans_id].append(produit)

            pairs_count = defaultdict(int)
            total_transactions = len(baskets)

            for items in baskets.values():
                if len(items) >= 2:
                    for i in range(len(items)):
                        for j in range(i + 1, len(items)):
                            pair = tuple(sorted([items[i], items[j]]))
                            pairs_count[pair] += 1

            if total_transactions == 0:
                return []

            min_count = int(total_transactions * min_support)
            frequent_pairs = [
                {
                    'produit1': pair[0],
                    'produit2': pair[1],
                    'count': count,
                    'support': round(count / total_transactions, 3)
                }
                for pair, count in pairs_count.items()
                if count >= min_count
            ]

            frequent_pairs.sort(key=lambda x: x['count'], reverse=True)
            return frequent_pairs[:20]
        finally:
            session.close()

    def get_all_produits(self):
        """Récupère tous les produits"""
        session = self.session
        try:
            return session.query(Produit).all()
        finally:
            session.close()

    def get_all_clients(self):
        """Récupère tous les clients"""
        session = self.session
        try:
            return session.query(Client).all()
        finally:
            session.close()

    def get_all_regions(self):
        """Récupère toutes les régions"""
        session = self.session
        try:
            return session.query(Region).all()
        finally:
            session.close()

    """User management methods"""

    def get_user_by_id(self, user_id: int):
        session = self.session
        try:
            return session.query(User).filter(User.id == user_id).first()
        finally:
            session.close()

    def get_user_by_username_or_email(self, identifier: str):
        """
        identifier can be username OR email
        """
        session = self.session
        try:
            return (
                session.query(User)
                .filter(
                    or_(User.username == identifier, User.email == identifier)
                )
                .first()
            )
        finally:
            session.close()

    def list_users(self):
        session = self.session
        try:
            return session.query(User).order_by(User.id.asc()).all()
        finally:
            session.close()

    def create_user(self, username: str, email: str, password: str, role: str = "Manager"):
        """
        Create a new user with hashed password.
        Returns the created User instance.
        """
        password_hash = generate_password_hash(password)

        session = self.session
        try:
            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            return user
        finally:
            session.close()

    def update_user(self, user_id: int, **fields):
        """
        Update username/email/role/password (if provided).
        fields can contain: username, email, role, password
        """
        session = self.session
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return None

            if "username" in fields and fields["username"]:
                user.username = fields["username"]
            if "email" in fields and fields["email"]:
                user.email = fields["email"]
            if "role" in fields and fields["role"]:
                user.role = fields["role"]
            if "password" in fields and fields["password"]:
                from werkzeug.security import generate_password_hash
                user.password_hash = generate_password_hash(fields["password"])

            session.commit()
            session.refresh(user)
            return user
        finally:
            session.close()

    def delete_user(self, user_id: int) -> bool:
        session = self.session
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return False
            session.delete(user)
            session.commit()
            return True
        finally:
            session.close()


# Instance globale
data_service = DataService()
