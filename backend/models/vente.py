from sqlalchemy import Column, Integer, Float, Date, ForeignKey, String
from sqlalchemy.orm import relationship
from models.database import Base
from datetime import datetime

class Vente(Base):
    """Modèle pour les transactions de vente"""
    
    __tablename__ = 'ventes'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, default=datetime.now().date())
    produit_id = Column(Integer, ForeignKey('produits.id'), nullable=False)
    client_id = Column(Integer, ForeignKey('clients.id'), nullable=False)
    region_id = Column(Integer, ForeignKey('regions.id'), nullable=False)
    quantite = Column(Float, nullable=False)
    prix_unitaire = Column(Float, nullable=False)
    montant_total = Column(Float, nullable=False)
    
    # Note: Pour supporter les achats multiples, on peut ajouter:
    # transaction_id pour grouper plusieurs produits dans une même vente
    transaction_id = Column(String(50), nullable=True)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'produit_id': self.produit_id,
            'client_id': self.client_id,
            'region_id': self.region_id,
            'quantite': self.quantite,
            'prix_unitaire': self.prix_unitaire,
            'montant_total': self.montant_total,
            'transaction_id': self.transaction_id
        }
    
    def __repr__(self):
        return f"<Vente {self.id} - {self.montant_total} DH>"