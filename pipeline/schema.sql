-- ============================================
-- SCHEMA : ecommerce_analytics
-- Architecture : Star Schema
-- ============================================

-- Schémas
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- ============================================
-- STAGING : Données brutes
-- ============================================
CREATE TABLE IF NOT EXISTS staging.stg_ventes (
    id_transaction  SERIAL PRIMARY KEY,
    date_vente      TIMESTAMP NOT NULL,
    canal_vente     VARCHAR(50),
    produit_nom     VARCHAR(100),
    quantite        INTEGER,
    prix_unitaire   NUMERIC(10,2),
    frais_logistique NUMERIC(10,2) DEFAULT 0,
    statut_paiement VARCHAR(50),
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- ANALYTICS : Vue nettoyée et enrichie
-- ============================================
CREATE OR REPLACE VIEW analytics.vw_performance AS
SELECT
    id_transaction,
    date_vente::DATE                                        AS date_vente,
    TO_CHAR(date_vente, 'YYYY-MM')                         AS mois,
    TO_CHAR(date_vente, 'YYYY-"W"IW')                      AS semaine,
    canal_vente,
    produit_nom,
    quantite,
    prix_unitaire,
    frais_logistique,
    statut_paiement,
    (quantite * prix_unitaire)                             AS chiffre_affaires,
    (quantite * prix_unitaire) - frais_logistique          AS profit_net,
    ROUND(
        ((quantite * prix_unitaire) - frais_logistique)
        / NULLIF(quantite * prix_unitaire, 0) * 100, 2
    )                                                      AS marge_nette_pct
FROM staging.stg_ventes
WHERE statut_paiement = 'Payé';

-- ============================================
-- ANALYTICS : KPIs agrégés par canal
-- ============================================
CREATE OR REPLACE VIEW analytics.vw_ventes_par_canal AS
SELECT
    canal_vente,
    COUNT(*)                        AS nb_ventes,
    SUM(quantite)                   AS total_quantite,
    ROUND(SUM(chiffre_affaires), 0) AS chiffre_affaires_total,
    ROUND(SUM(profit_net), 0)       AS profit_net_total,
    ROUND(AVG(profit_net), 0)       AS panier_moyen,
    ROUND(AVG(marge_nette_pct), 2)  AS marge_moyenne_pct,
    ROUND(
        SUM(profit_net) / NULLIF(SUM(chiffre_affaires), 0) * 100, 2
    )                               AS pourcentage_profit
FROM analytics.vw_performance
GROUP BY canal_vente
ORDER BY profit_net_total DESC;

-- ============================================
-- ANALYTICS : KPIs agrégés par produit
-- ============================================
CREATE OR REPLACE VIEW analytics.vw_ventes_par_produit AS
SELECT
    produit_nom,
    COUNT(*)                        AS nb_transactions,
    SUM(quantite)                   AS total_quantite,
    ROUND(SUM(chiffre_affaires), 0) AS chiffre_affaires_total,
    ROUND(SUM(profit_net), 0)       AS profit_net_total,
    ROUND(AVG(prix_unitaire), 0)    AS prix_moyen,
    ROUND(AVG(marge_nette_pct), 2)  AS marge_moyenne_pct
FROM analytics.vw_performance
GROUP BY produit_nom
ORDER BY profit_net_total DESC;

-- ============================================
-- ANALYTICS : Évolution mensuelle
-- ============================================
CREATE OR REPLACE VIEW analytics.vw_evolution_mensuelle AS
SELECT
    mois,
    COUNT(*)                        AS nb_ventes,
    ROUND(SUM(chiffre_affaires), 0) AS chiffre_affaires,
    ROUND(SUM(profit_net), 0)       AS profit_net,
    ROUND(AVG(marge_nette_pct), 2)  AS marge_pct
FROM analytics.vw_performance
GROUP BY mois
ORDER BY mois;
