from fastapi import APIRouter
from app.config import query_df
import math

router = APIRouter()

def safe(val):
    """Convertit les valeurs numpy/NaN en types Python natifs."""
    if val is None:
        return 0
    try:
        if math.isnan(float(val)):
            return 0
    except Exception:
        pass
    return val

@router.get("/kpis")
def get_kpis():
    """KPIs globaux : CA, Profit net, AOV, Marge."""
    df = query_df("""
        SELECT
            COUNT(*)                        AS nb_transactions,
            SUM(quantite)                   AS total_unites,
            ROUND(SUM(chiffre_affaires), 0) AS chiffre_affaires,
            ROUND(SUM(profit_net), 0)       AS profit_net,
            ROUND(AVG(profit_net), 0)       AS aov,
            ROUND(AVG(marge_nette_pct), 2)  AS marge_pct
        FROM analytics.vw_performance
    """)
    row = df.iloc[0].to_dict()
    return {k: safe(v) for k, v in row.items()}

@router.get("/canal")
def get_canal():
    """Performance par canal de vente."""
    df = query_df("SELECT * FROM analytics.vw_ventes_par_canal")
    return df.fillna(0).to_dict(orient="records")

@router.get("/produit")
def get_produit():
    """Performance par produit."""
    df = query_df("SELECT * FROM analytics.vw_ventes_par_produit")
    return df.fillna(0).to_dict(orient="records")

@router.get("/evolution")
def get_evolution():
    """Évolution mensuelle du CA et profit."""
    df = query_df("SELECT * FROM analytics.vw_evolution_mensuelle")
    return df.fillna(0).to_dict(orient="records")

@router.get("/transactions")
def get_transactions(limit: int = 50):
    """Dernières transactions."""
    df = query_df(f"""
        SELECT
            id_transaction,
            date_vente,
            canal_vente,
            produit_nom,
            quantite,
            prix_unitaire,
            frais_logistique,
            statut_paiement,
            chiffre_affaires,
            profit_net,
            marge_nette_pct
        FROM analytics.vw_performance
        ORDER BY date_vente DESC
        LIMIT {limit}
    """)
    df['date_vente'] = df['date_vente'].astype(str)
    return df.fillna(0).to_dict(orient="records")

@router.get("/statuts")
def get_statuts():
    """Répartition des statuts de paiement (toutes ventes)."""
    df = query_df("""
        SELECT statut_paiement, COUNT(*) AS nb
        FROM staging.stg_ventes
        GROUP BY statut_paiement
        ORDER BY nb DESC
    """)
    return df.fillna(0).to_dict(orient="records")
