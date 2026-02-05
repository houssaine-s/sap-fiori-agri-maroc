from sqlalchemy import Column, Integer, String, Float, Text
from models.database import Base

class Produit(Base):
    """Modèle pour les produits agricoles"""
    
    __tablename__ = 'produits'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), nullable=False)
    categorie = Column(String(50), nullable=False)
    prix_moyen = Column(Float, nullable=False)
    unite = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'categorie': self.categorie,
            'prix_moyen': self.prix_moyen,
            'unite': self.unite,
            'description': self.description
        }
    
    def __repr__(self):
        return f"<Produit {self.nom} - {self.categorie}>"