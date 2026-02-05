"""
Script pour peupler la base de données avec des données RÉALISTES du Maroc
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from faker import Faker
from datetime import datetime, timedelta
import random
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import Config
from models import Produit, Client, Region, Vente

fake = Faker('ar_AA')  # Arabe pour les noms
fake_fr = Faker('fr_FR')  # Français pour quelques noms

# Données réalistes du Maroc
REGIONS_MAROC = [
    {"nom": "Casablanca-Settat", "code": "CS", "lat": 33.5731, "lon": -7.5898, "pop": 6861739},
    {"nom": "Rabat-Salé-Kénitra", "code": "RSK", "lat": 34.0209, "lon": -6.8416, "pop": 4580866},
    {"nom": "Fès-Meknès", "code": "FM", "lat": 34.0331, "lon": -5.0003, "pop": 4236892},
    {"nom": "Marrakech-Safi", "code": "MS", "lat": 31.6295, "lon": -7.9811, "pop": 4520569},
    {"nom": "Tanger-Tétouan-Al Hoceïma", "code": "TTA", "lat": 35.7595, "lon": -5.8340, "pop": 3556729},
    {"nom": "Souss-Massa", "code": "SM", "lat": 30.4278, "lon": -9.5981, "pop": 2676847},
    {"nom": "Béni Mellal-Khénifra", "code": "BMK", "lat": 32.3372, "lon": -6.3498, "pop": 2520776},
    {"nom": "Oriental", "code": "OR", "lat": 34.6814, "lon": -1.9086, "pop": 2314346},
    {"nom": "Drâa-Tafilalet", "code": "DT", "lat": 31.9314, "lon": -4.4325, "pop": 1635008},
    {"nom": "Guelmim-Oued Noun", "code": "GON", "lat": 28.9870, "lon": -10.0574, "pop": 433757},
    {"nom": "Laâyoune-Sakia El Hamra", "code": "LSH", "lat": 27.1536, "lon": -13.2033, "pop": 367758},
    {"nom": "Dakhla-Oued Ed-Dahab", "code": "DOD", "lat": 23.7158, "lon": -15.9582, "pop": 142955}
]

# Mapping Région -> Villes principales
VILLES_PAR_REGION = {
    "Casablanca-Settat": ["Casablanca", "Settat", "El Jadida", "Mohammedia", "Berrechid"],
    "Rabat-Salé-Kénitra": ["Rabat", "Salé", "Kénitra", "Témara", "Khémisset"],
    "Fès-Meknès": ["Fès", "Meknès", "Ifrane", "Sefrou", "Errachidia"],
    "Marrakech-Safi": ["Marrakech", "Safi", "Essaouira", "El Kelâa des Sraghna"],
    "Tanger-Tétouan-Al Hoceïma": ["Tanger", "Tétouan", "Al Hoceïma", "Larache", "Chefchaouen"],
    "Souss-Massa": ["Agadir", "Inezgane", "Tiznit", "Taroudant"],
    "Béni Mellal-Khénifra": ["Béni Mellal", "Khénifra", "Khouribga", "Fquih Ben Salah"],
    "Oriental": ["Oujda", "Nador", "Berkane", "Taourirt"],
    "Drâa-Tafilalet": ["Ouarzazate", "Errachidia", "Zagora", "Tinghir"],
    "Guelmim-Oued Noun": ["Guelmim", "Tan-Tan", "Sidi Ifni"],
    "Laâyoune-Sakia El Hamra": ["Laâyoune", "Boujdour", "Tarfaya"],
    "Dakhla-Oued Ed-Dahab": ["Dakhla", "Aousserd"]
}

PRODUITS_AGRICOLES = [
    # Fruits
    ("Oranges", "Agrumes", 4.5, "kg"),
    ("Clémentines", "Agrumes", 5.0, "kg"),
    ("Citrons", "Agrumes", 3.5, "kg"),
    ("Tomates", "Légumes", 3.0, "kg"),
    ("Pommes de terre", "Légumes", 2.5, "kg"),
    ("Oignons", "Légumes", 2.0, "kg"),
    ("Carottes", "Légumes", 2.8, "kg"),
    ("Courgettes", "Légumes", 3.5, "kg"),
    ("Aubergines", "Légumes", 4.0, "kg"),
    ("Poivrons", "Légumes", 4.5, "kg"),
    ("Dattes Medjool", "Fruits secs", 45.0, "kg"),
    ("Amandes", "Fruits secs", 80.0, "kg"),
    ("Figues", "Fruits", 12.0, "kg"),
    ("Raisins", "Fruits", 8.0, "kg"),
    ("Melons", "Fruits", 3.0, "kg"),
    ("Pastèques", "Fruits", 2.5, "kg"),
    ("Fraises", "Fruits", 15.0, "kg"),
    ("Avocats", "Fruits", 25.0, "kg"),
    ("Blé tendre", "Céréales", 3.2, "quintal"),
    ("Blé dur", "Céréales", 3.5, "quintal"),
    ("Orge", "Céréales", 2.8, "quintal"),
    ("Maïs", "Céréales", 3.0, "quintal"),
    ("Olives", "Huiles", 6.0, "kg"),
    ("Huile d'olive", "Huiles", 60.0, "litre"),
    ("Huile d'argan", "Huiles", 250.0, "litre"),
]

TYPES_CLIENTS = ["Coopérative", "Grossiste", "Détaillant", "Exportateur", "Transformateur"]

# Noms marocains réalistes pour entreprises
PREFIXES_ENTREPRISE = [
    "Coopérative", "Société", "Entreprise", "Groupe", "Ferme",
    "Domaine", "Exploitation", "Union", "Association"
]

NOMS_MAROCAINS = [
    "Al Baraka", "Al Amal", "Al Mountada", "Assala", "Tawfiq",
    "Atlas", "Sahara", "Rif", "Idrissia", "Alaouite",
    "Nakhil", "Zeitoun", "Tamr", "Fellah", "Moulay",
    "Kasbah", "Medina", "Souk", "Ifrane", "Azrou",
    "Draa", "Souss", "Tadla", "Gharb", "Haouz"
]

def generate_moroccan_phone():
    """Génère un numéro de téléphone marocain réaliste"""
    # 85% numéros marocains, 15% étrangers
    if random.random() < 0.85:
        prefix = random.choice(["+2126", "+2127", "+2125"])  # Opérateurs marocains
        number = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        return f"{prefix}{number}"
    else:
        # Numéros étrangers (France, Espagne, etc.)
        prefix = random.choice(["+33", "+34", "+971"])  # FR, ES, UAE
        number = ''.join([str(random.randint(0, 9)) for _ in range(9)])
        return f"{prefix}{number}"

def generate_moroccan_company_name():
    """Génère un nom d'entreprise marocain réaliste"""
    # 80% noms arabes/marocains, 20% noms français/internationaux
    if random.random() < 0.80:
        prefix = random.choice(PREFIXES_ENTREPRISE)
        nom = random.choice(NOMS_MAROCAINS)
        suffix = random.choice(["", " Agricole", " du Maroc", " Bio", " Export"])
        return f"{prefix} {nom}{suffix}"
    else:
        return fake_fr.company()

def get_region_for_city(city):
    """Retourne la région correspondant à une ville"""
    for region_name, cities in VILLES_PAR_REGION.items():
        if city in cities:
            return region_name
    return "Casablanca-Settat"  # Défaut

def seed_regions(session):
    """Insérer les 12 régions du Maroc"""
    print("\n🗺️  Insertion des régions...")
    
    for r in REGIONS_MAROC:
        region = Region(
            nom=r["nom"],
            code=r["code"],
            latitude=r["lat"],
            longitude=r["lon"],
            population=r["pop"]
        )
        session.add(region)
    
    session.commit()
    print(f"   ✅ {len(REGIONS_MAROC)} régions insérées")
    return {r["nom"]: session.query(Region).filter_by(nom=r["nom"]).first().id for r in REGIONS_MAROC}

def seed_produits(session):
    """Insérer les produits agricoles"""
    print("\n🌾 Insertion des produits...")
    
    for nom, cat, prix, unite in PRODUITS_AGRICOLES:
        produit = Produit(
            nom=nom,
            categorie=cat,
            prix_moyen=prix,
            unite=unite,
            description=f"Produit agricole marocain de qualité : {nom}"
        )
        session.add(produit)
    
    session.commit()
    print(f"   ✅ {len(PRODUITS_AGRICOLES)} produits insérés")

def seed_clients(session, count=200):
    """Générer des clients fictifs avec des données marocaines réalistes"""
    print(f"\n👥 Génération de {count} clients marocains...")
    
    clients_data = []
    
    for _ in range(count):
        # Choisir une région aléatoire
        region_name = random.choice(list(VILLES_PAR_REGION.keys()))
        ville = random.choice(VILLES_PAR_REGION[region_name])
        
        client = Client(
            nom=generate_moroccan_company_name(),
            type=random.choice(TYPES_CLIENTS),
            ville=ville,
            telephone=generate_moroccan_phone(),
            email=fake_fr.company_email()
        )
        session.add(client)
        
        # Stocker les infos pour les ventes
        clients_data.append({
            'client': client,
            'ville': ville,
            'region': region_name
        })
    
    session.commit()
    print(f"   ✅ {count} clients générés")
    print(f"   📱 ~85% numéros marocains (+2126/7/5)")
    print(f"   🏢 ~80% noms d'entreprises marocains")
    
    return clients_data

def seed_ventes(session, clients_data, regions_map, count=5000):
    """Générer des transactions de vente RÉALISTES"""
    print(f"\n💰 Génération de {count} ventes réalistes...")
    
    # Récupérer les produits
    produits = session.query(Produit).all()
    
    # Date de début : il y a 2 ans
    start_date = datetime.now() - timedelta(days=730)
    
    transaction_counter = 1
    ventes_count = 0
    transactions_multi = 0
    ventes_meme_region = 0
    ventes_autre_region = 0
    
    while ventes_count < count:
        # IMPORTANT : 60% de transactions avec PLUSIEURS produits (pour ML)
        is_multi_product = random.random() < 0.60
        transaction_id = f"TRX{transaction_counter:06d}"
        
        # Sélectionner un client
        client_info = random.choice(clients_data)
        client = client_info['client']
        client_ville = client_info['ville']
        client_region = client_info['region']
        
        # Déterminer la région d'achat
        # 85% achètent dans leur région, 15% dans une autre
        if random.random() < 0.85:
            # Achat dans la même région
            region_achat = client_region
            ventes_meme_region += 1
        else:
            # Achat dans une région différente (voyage, transfert, etc.)
            autres_regions = [r for r in REGIONS_MAROC if r["nom"] != client_region]
            region_achat = random.choice(autres_regions)["nom"]
            ventes_autre_region += 1
        
        region_id = regions_map[region_achat]
        
        # Sélection des produits
        if is_multi_product:
            # Acheter entre 2 et 5 produits
            nb_produits = random.randint(2, 5)
            selected_products = random.sample(produits, min(nb_produits, len(produits)))
            transactions_multi += 1
        else:
            selected_products = [random.choice(produits)]
        
        # Même date pour tous les produits de la transaction
        date_vente = start_date + timedelta(days=random.randint(0, 730))
        
        # Créer les ventes pour chaque produit
        for produit in selected_products:
            # Variation de prix ±20%
            prix = produit.prix_moyen * random.uniform(0.8, 1.2)
            
            # Quantité selon le type de produit
            if produit.unite == "quintal":
                qte = random.randint(10, 100)
            elif produit.unite == "litre":
                qte = random.randint(20, 200)
            else:  # kg
                qte = random.randint(50, 500)
            
            vente = Vente(
                date=date_vente.date(),
                produit_id=produit.id,
                client_id=client.id,
                region_id=region_id,
                quantite=qte,
                prix_unitaire=round(prix, 2),
                montant_total=round(qte * prix, 2),
                transaction_id=transaction_id if is_multi_product else None
            )
            session.add(vente)
            ventes_count += 1
            
            if ventes_count >= count:
                break
        
        transaction_counter += 1
    
    session.commit()
    
    print(f"   ✅ {ventes_count} ventes générées")
    print(f"   📦 {transactions_multi} transactions multi-produits (~60%)")
    print(f"   🏠 {ventes_meme_region} achats dans la région du client (~85%)")
    print(f"   ✈️  {ventes_autre_region} achats hors région (~15%)")

def main():
    """Fonction principale"""
    print("=" * 70)
    print("🇲🇦  SEED DATA - Agri Maroc (Données Réalistes)")
    print("=" * 70)
    
    # Connexion
    engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Insertion des données
        regions_map = seed_regions(session)
        seed_produits(session)
        clients_data = seed_clients(session, count=200)
        seed_ventes(session, clients_data, regions_map, count=5000)
        
        print("\n" + "=" * 70)
        print("✅ SEED TERMINÉ AVEC SUCCÈS !")
        print("=" * 70)
        print("\n📊 Résumé des données réalistes :")
        print("   • Numéros marocains : +2126/7/5 (85%)")
        print("   • Noms d'entreprises marocains (80%)")
        print("   • Achats dans la région du client (85%)")
        print("   • Transactions multi-produits (60%) 👈 IMPORTANT pour ML")
        
    except Exception as e:
        print(f"\n❌ Erreur : {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    main()