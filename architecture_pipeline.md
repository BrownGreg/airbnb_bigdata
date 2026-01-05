# Architecture du pipeline (matin)

Sources -> ETL Python -> Elasticsearch -> Kibana

```
[listings_paris.csv]   [listings_lyon.csv]
          \                 /
           \               /
            \   1_clean_data.py (Pandas)
             \      - nettoyage prix
              \     - construction location lat,lon
               \    - ajout target_city
                \   - export Parquet
                 \  \
                  \  \__ airbnb_clean.parquet
                   \
                    \__ (TP suivant) load_to_elasticsearch.py -> Elasticsearch index airbnb-listings
                                              |
                                              v
                                           Kibana (visualisation)
```

Notes :
- Pas d'import manuel; le pipeline lit les CSV, nettoie, exporte en Parquet puis alimente Elasticsearch.
- L'index `airbnb-listings` utilise un mapping strict pour garantir les types (geo_point pour location, float pour price).
