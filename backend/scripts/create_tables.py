"""
Script pour créer toutes les tables dans la base de données MySQL
"""

import sys
import os

# Ajouter le chemin du backend au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import Config
from models.database import db, Base
from models import Produit, Client, Region, Vente, User
from sqlalchemy import create_engine

def create_tables():
    """Crée toutes les tables dans la base de données"""
    
    print("🔗 Connexion à la base de données...")
    print(f"   Host: {Config.MYSQL_HOST}")
    print(f"   Database: {Config.MYSQL_DATABASE}")
    print(f"   User: {Config.MYSQL_USER}")
    
    try:
        # Créer l'engine
        engine = create_engine(
            Config.SQLALCHEMY_DATABASE_URI,
            echo=True  # Afficher les requêtes SQL
        )
        
        print("\n🗑️  Suppression des anciennes tables (si elles existent)...")
        Base.metadata.drop_all(engine)
        
        print("\n✨ Création des nouvelles tables...")
        Base.metadata.create_all(engine)
        
        print("\n✅ Tables créées avec succès !")
        print("\n📋 Tables créées :")
        print("   - produits")
        print("   - clients")
        print("   - regions")
        print("   - ventes")
        print("   - users")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de la création des tables : {e}")
        sys.exit(1)

if __name__ == "__main__":
    create_tables()