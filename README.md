# AirBnB Market Analyzer (matin)

Contenu mis en place (tout sauf le dernier TP d'injection) :
- Analyse et selection de colonnes : voir analyse_donnees.md.
- Schema d'architecture : voir architecture_pipeline.md.
- Mapping Elasticsearch strict : mapping_airbnb_listings.json.
- Script de nettoyage/normalisation : 1_clean_data.py (export Parquet).

## Prerequis
- Docker (pour Elasticsearch/Kibana).
- Python 3.12 et dependances : `pip install -r requirements.txt` (dans le venv deja configure ici: .venv/).
	- Le client Elasticsearch est pince en 8.x pour rester compatible avec un cluster 8.x.

## Demarrage des services (TP0)
1) Lancer Elasticsearch et Kibana (compose ou containers individuels).
2) Verifier les URLs : http://localhost:9200 et http://localhost:5601 .

## Mapping de l'index (TP3)
Dans Kibana > Dev Tools, creer l'index avec le mapping fourni :

```
PUT airbnb-listings
<copier le JSON de mapping_airbnb_listings.json>
```

## Nettoyage des CSV (TP4 - partie A uniquement)
Les CSV sont places dans `data/`.
```
/.venv/bin/python 1_clean_data.py --paris data/listings_paris.csv --lyon data/listings_lyon.csv --out airbnb_clean.parquet
```

- Le script ajoute `target_city`, nettoie `price`, construit `location` (lat,lon) et conserve les champs utilises dans le mapping.
- Le fichier `airbnb_clean.parquet` est pret pour l'injection (TP suivant non realise ici).

## Injection Elasticsearch (TP4 - partie B)
1) S'assurer que l'index existe avec le mapping (fait via Dev Tools ou curl).
2) Envoyer les donnees nettoyees :
```
/.venv/bin/python load_to_elasticsearch.py --parquet airbnb_clean.parquet --es-url http://localhost:9200 --index airbnb-listings --batch-size 2000
```
3) Verifier le volume :
```
curl http://localhost:9200/airbnb-listings/_count
```

## Fichiers clefs
- analyse_donnees.md : colonnes retenues et nettoyage.
- architecture_pipeline.md : schema de flux.
- mapping_airbnb_listings.json : mapping strict de l'index.
- 1_clean_data.py : ETL de nettoyage et export Parquet.
