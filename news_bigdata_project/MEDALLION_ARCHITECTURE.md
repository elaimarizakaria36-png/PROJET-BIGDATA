# Architecture Médaillon (Medallion Architecture)

Cette architecture divise le data lake en trois couches de transformation progressive :

## 1. Bronze Layer (Couche Brute)
**Objectif** : Stocker les données brutes du scraping sans transformation
**Format** : CSV, JSON
**Localisation** : `data/bronze/`
**Caractéristiques** :
- Données exactes telles que scrapées
- Pas de nettoyage ni transformation
- Source unique : Web scraping

### Fichiers exemples :
- `hespress.csv` / `hespress.json` - Articles Hespress bruts
- `cnn.csv` / `cnn.json` - Articles CNN bruts

---

## 2. Silver Layer (Couche Nettoyée)
**Objectif** : Nettoyer, normaliser et valider les données de la couche Bronze
**Format** : CSV, Parquet
**Localisation** : `data/silver/`
**Transformations** :
- Nettoyage des valeurs manquantes
- Suppression des doublons
- Validation du format des dates
- Normalisation du texte (minuscules, accents)
- Validation des URLs

### Processus Silver :
```
Bronze → Nettoyage → Validation → Silver
```

---

## 3. Gold Layer (Couche Prête pour Analyse)
**Objectif** : Données analysables et prêtes pour la visualisation
**Format** : Parquet, SQL Server
**Localisation** : `data/gold/`
**Transformations** :
- Agrégations par source/catégorie
- Calculs de statistiques
- Jointures croisées (fusion multi-sources)
- Indexation pour recherche rapide

### Cas d'usage Gold :
- Tableaux de bord Power BI
- Requêtes analytiques SQL Server
- Modèles de machine learning

---

## Flux de Données

```
┌─────────────────────────┐
│  Web Scraping           │
│ (Hespress, CNN)         │
└────────────┬────────────┘
             │
             ↓
┌─────────────────────────┐
│  BRONZE LAYER           │
│  (Raw Data)             │
│  CSV / JSON             │
└────────────┬────────────┘
             │
             ↓ (Transformation)
┌─────────────────────────┐
│  SILVER LAYER           │
│  (Clean Data)           │
│  Parquet / CSV          │
└────────────┬────────────┘
             │
             ↓ (Agrégation)
┌─────────────────────────┐
│  GOLD LAYER             │
│  (Analytics Ready)      │
│  SQL Server / Parquet   │
└────────────┬────────────┘
             │
             ↓
┌─────────────────────────┐
│  Power BI Dashboard     │
│  Analytics & Reports    │
└─────────────────────────┘
```

---

## Outils par Couche

| Couche | Langage | Outil | Format |
|--------|---------|-------|--------|
| Bronze | Python | BeautifulSoup / Requests | CSV, JSON |
| Silver | Python / Pandas | ETL Scripts | Parquet, CSV |
| Gold | Python / SQL | SQL Server, Spark | SQL Server, Parquet |

---

## Exemple de Pipeline

1. **Scraping** → Hespress et CNN données brutes
2. **Bronze** → Stockage CSV/JSON tel quel
3. **Silver** → Nettoyage des données (pandas)
4. **Gold** → Agrégation par catégorie et source
5. **Visualisation** → Power BI dashboard

