"""Tableau de bord : répond aux 3 questions métier, lu uniquement depuis les marts dbt."""
from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

DB = Path(__file__).resolve().parents[1] / "data" / "dev.duckdb"

st.set_page_config(page_title="Energy Data Platform", layout="wide")


@st.cache_data(ttl=600)
def query(sql: str) -> pd.DataFrame:
    # Connexion éphémère en lecture seule : on ne garde aucun verrou sur la base
    con = duckdb.connect(str(DB), read_only=True)
    try:
        con.execute("SET TimeZone='UTC'")
        return con.execute(sql).df()
    finally:
        con.close()


st.title("Energy Data Platform")
st.caption("eCO2mix (RTE) et Open-Meteo, lus depuis les marts dbt (fct_energy_hourly, dim_region).")

# --- Santé des données -------------------------------------------------------
sante = query("""
    select count(*) as lignes,
           max(hour_utc) as derniere_heure,
           (select count(*) from main.stg_eco2mix_quarantine) as quarantaine
    from main.fct_energy_hourly
""").iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("Lignes dans la table de faits", f"{int(sante['lignes']):,}".replace(",", " "))
c2.metric("Dernière heure disponible (UTC)", str(sante["derniere_heure"])[:16])
c3.metric("Lignes en quarantaine", int(sante["quarantaine"]))

# --- Question 1 --------------------------------------------------------------
st.header("1. Part de renouvelable par région")
mensuel = query("""
    select date_trunc('month', f.date_day) as mois,
           r.region_name as region,
           sum(f.renouvelable_mw) / sum(f.production_mw) as part
    from main.fct_energy_hourly f
    join main.dim_region r on r.region_key = f.region_key
    group by 1, 2
    order by 1
""")
st.line_chart(mensuel.pivot(index="mois", columns="region", values="part"))

par_heure = query("""
    select extract(hour from f.hour_utc) as heure_utc,
           r.region_name as region,
           sum(f.renouvelable_mw) / sum(f.production_mw) as part
    from main.fct_energy_hourly f
    join main.dim_region r on r.region_key = f.region_key
    group by 1, 2
    order by 1
""")
st.caption("Profil sur 24 h (heure UTC)")
st.line_chart(par_heure.pivot(index="heure_utc", columns="region", values="part"))
st.caption("Renouvelable = éolien + solaire + hydraulique + bioénergies (thermique et nucléaire exclus).")

# --- Question 2 --------------------------------------------------------------
st.header("2. La consommation suit-elle la température ?")
conso = query("""
    select round(temperature_c / 2) * 2 as tranche_temperature_c,
           avg(consommation_mw) as conso_moyenne_mw
    from main.fct_energy_hourly
    where temperature_c is not null and consommation_mw is not null
    group by 1
    order by 1
""")
st.line_chart(conso, x="tranche_temperature_c", y="conso_moyenne_mw")

corr = query("""
    select r.region_name as region,
           corr(f.consommation_mw, f.temperature_c) as correlation
    from main.fct_energy_hourly f
    join main.dim_region r on r.region_key = f.region_key
    where f.temperature_c is not null and f.consommation_mw is not null
    group by 1
    order by 2
""")
st.caption("Corrélation consommation / température par région (négative = plus de consommation quand il fait froid)")
st.bar_chart(corr, x="region", y="correlation")

# --- Question 3 --------------------------------------------------------------
st.header("3. Régions exportatrices ou importatrices")
solde = query("""
    select r.region_name as region,
           avg(f.ech_physiques_mw) as solde_moyen_mw
    from main.fct_energy_hourly f
    join main.dim_region r on r.region_key = f.region_key
    group by 1
    order by 2
""")
st.caption("Solde moyen en MW : négatif = exportatrice, positif = importatrice")
st.bar_chart(solde, x="region", y="solde_moyen_mw")

solde_h = query("""
    select extract(hour from f.hour_utc) as heure_utc,
           r.region_name as region,
           avg(f.ech_physiques_mw) as solde_moyen_mw
    from main.fct_energy_hourly f
    join main.dim_region r on r.region_key = f.region_key
    group by 1, 2
    order by 1
""")
st.caption("Solde moyen par heure UTC")
st.line_chart(solde_h.pivot(index="heure_utc", columns="region", values="solde_moyen_mw"))