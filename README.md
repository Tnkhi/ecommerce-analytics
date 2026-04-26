# E-Commerce Analytics Dashboard

Pipeline ETL complet avec dashboard web interactif. Remplace Power BI par une interface web moderne accessible depuis n'importe quel navigateur.

## Architecture

```
PostgreSQL (Star Schema)
├── staging.stg_ventes          ← Données brutes
└── analytics.vw_performance    ← Vue nettoyée + KPIs
    ├── vw_ventes_par_canal
    ├── vw_ventes_par_produit
    └── vw_evolution_mensuelle
```

## Stack technique

- **Pipeline** : Python, psycopg2, pandas
- **Base de données** : PostgreSQL, Star Schema
- **Backend** : FastAPI, SQLAlchemy
- **Dashboard** : HTML/CSS/JS, Chart.js
- **Export** : PDF via jsPDF

## KPIs trackés

- Profit Net Total (XAF)
- Chiffre d'Affaires brut
- Marge nette moyenne (%)
- Panier Moyen / AOV
- Performance par canal de vente (WhatsApp, Site Web, Magasin)
- Performance par produit
- Évolution mensuelle CA vs Profit

## Installation

### 1. Créer la base de données

Dans pgAdmin, crée une base `ecommerce_analytics`, puis exécute `pipeline/schema.sql`.

### 2. Configurer l'environnement

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Renomme `.env.example` en `.env` :
```env
DATABASE_URL=postgresql://postgres:TON_MOT_DE_PASSE@localhost:5432/ecommerce_analytics
SECRET_KEY=secret
```

### 3. Lancer le pipeline

```bash
.\RUN_PIPELINE.bat
```

Ou manuellement :
```bash
python pipeline/generate_data.py
uvicorn app.main:app --reload
```

Ouvre **http://127.0.0.1:8000**

## Auteur

Développé par **Hilarion Tchinda Nkengne**
