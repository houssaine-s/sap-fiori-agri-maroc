from sqlalchemy import Column, Integer, String, Float
from models.database import Base

class Region(Base):
    """Modèle pour les régions du Maroc"""
    
    __tablename__ = 'regions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), nullable=False, unique=True)
    code = Column(String(10), nullable=False, unique=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    population = Column(Integer, nullable=True)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'code': self.code,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'population': self.population
        }
    
    def __repr__(self):
        return f"<Region {self.nom} ({self.code})>"