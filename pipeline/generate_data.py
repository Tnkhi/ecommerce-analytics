"""
Pipeline d'ingestion des données de ventes e-commerce.
Génère et insère des données simulées dans PostgreSQL.
"""
import psycopg2
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

# ============================================
# Configuration des données
# ============================================
PRODUITS = [
    ('Pneu Triangle 205/55R16', 35000),
    ('Huile Moteur Total 5L',   25000),
    ('Batterie 70Ah',           45000),
    ('Plaquettes de frein',     12000),
    ('Filtre à air',             5000),
]

CANAUX  = ['WhatsApp', 'Site Web', 'Magasin']
STATUTS = ['Payé', 'En attente', 'Annulé']

# Pondérations réalistes
STATUT_WEIGHTS  = [0.70, 0.20, 0.10]   # 70% Payé
CANAL_WEIGHTS   = [0.40, 0.35, 0.25]   # WhatsApp dominant

def generate_sales(n: int = 200) -> list[tuple]:
    sales = []
    start_date = datetime(2026, 1, 1)

    for _ in range(n):
        produit, prix_base = random.choice(PRODUITS)
        canal   = random.choices(CANAUX,  weights=CANAL_WEIGHTS)[0]
        statut  = random.choices(STATUTS, weights=STATUT_WEIGHTS)[0]
        qte     = random.randint(1, 5)
        date_v  = start_date + timedelta(days=random.randint(0, 90))
        frais   = random.randint(500, 3000) if canal != 'Magasin' else 0

        # Légère variation de prix ±10%
        prix = round(prix_base * random.uniform(0.90, 1.10))

        sales.append((date_v, canal, produit, qte, prix, frais, statut))

    return sales

def run_pipeline(n: int = 200):
    db_url = os.getenv("DATABASE_URL", "")
    if not db_url:
        print("❌ DATABASE_URL manquant dans .env")
        return

    # Parser l'URL PostgreSQL
    import re
    m = re.match(r'postgresql://(\w+):(.+)@([\w.]+):(\d+)/(\w+)', db_url)
    if not m:
        print("❌ Format DATABASE_URL invalide")
        return

    user, password, host, port, dbname = m.groups()

    try:
        conn = psycopg2.connect(dbname=dbname, user=user, password=password, host=host, port=port)
        cur  = conn.cursor()

        # Vider la table pour éviter les doublons lors des relances
        cur.execute("TRUNCATE staging.stg_ventes RESTART IDENTITY;")

        data  = generate_sales(n)
        query = """
            INSERT INTO staging.stg_ventes
                (date_vente, canal_vente, produit_nom, quantite, prix_unitaire, frais_logistique, statut_paiement)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cur.executemany(query, data)
        conn.commit()

        print(f"✅ {len(data)} ventes insérées avec succès !")
        print(f"   Dont ~{int(len(data)*0.7)} avec statut 'Payé' (disponibles dans les vues analytics)")

        cur.close()
        conn.close()

    except Exception as e:
        print(f"❌ ERREUR : {e}")

if __name__ == "__main__":
    run_pipeline(200)
