# TODO - Corriger “le projet n’affiche rien” (job_market_bigdata)

## Étape 1
- Diagnostiquer pourquoi `frontend/app.py` affiche “No data available” (SQL vide / connexion SQL KO).

## Étape 2
- Ajouter fallback dans `job_market_bigdata/frontend/app.py`:
  - si `df.empty` => charger `data/silver/all_sources_cleaned.csv`
  - afficher KPIs/charts au lieu d’un retour immédiat.

## Étape 3
- Relancer Streamlit et vérifier que l’UI affiche bien au moins le titre + KPIs.

