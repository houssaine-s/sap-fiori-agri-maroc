from sqlalchemy import Column, Integer, String
from models.database import Base

class Client(Base):
    """Modèle pour les clients"""
    
    __tablename__ = 'clients'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), nullable=False)
    type = Column(String(50), nullable=False)  # Coopérative, Grossiste, Détaillant, etc.
    ville = Column(String(100), nullable=False)
    telephone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'type': self.type,
            'ville': self.ville,
            'telephone': self.telephone,
            'email': self.email
        }
    
    def __repr__(self):
        return f"<Client {self.nom} - {self.type}>"