# Analyse des donnees Airbnb (Paris et Lyon)

## Apercu des jeux de donnees bruts
| Ville | Lignes | Colonnes clefs presentes | Particularites | Source |
| --- | --- | --- | --- | --- |
| Paris | 81 853 | id, name, host_id, host_name, neighbourhood, latitude, longitude, room_type, price, minimum_nights, number_of_reviews, last_review, reviews_per_month, calculated_host_listings_count, availability_365, number_of_reviews_ltm, license | `price` est vide pour 100 % des lignes; `neighbourhood_group` est vide | data/listings_paris.csv |
| Lyon | 9 647 | memes colonnes que Paris | `price` est numerique mais absent pour 45,5 % des lignes; valeurs min/max 12 → 2 281 € | data/listings_lyon.csv |

`neighbourhood_group` est vide dans les deux fichiers et sera exclus du schema.

## Colonnes retenues (14 champs bruts + 2 derives)
| Domaine | Colonne | Statut | Interet investisseur |
| --- | --- | --- | --- |
| Identifiant | id | brut | cle technique pour dedupliquer/mettre a jour.
| Listing | name | brut | referencer le bien dans Kibana.
| Hote | host_id | brut | suivre la recurrence d'un hote et ses risques.
| Hote | host_name | brut | verification manuelle si besoin.
| Hote | calculated_host_listings_count | brut | mesurer le niveau de professionnalisation de l'hote.
| Localisation | neighbourhood | brut | etude par quartier (cartes + agrégations).
| Localisation | latitude | brut | composant geo_point.
| Localisation | longitude | brut | composant geo_point.
| Offre | room_type | brut | segmentation (entier, privé, hotel...).
| Offre | minimum_nights | brut | contrainte sejour; identifie les annonces orientées long terme.
| Performance | number_of_reviews | brut | proxy traction historique.
| Performance | reviews_per_month | brut | proxy fraicheur de la demande.
| Performance | availability_365 | brut | proxy taux d'occupation (365 - disponibilité).
| Finance | price | brut | variable principale pour comparer les villes/quartiers.
| Conformite | license | brut | verifier la presence d'une autorisation municipale.
| Origine | target_city | derive | indique Paris ou Lyon pour faciliter les filtres/dashboards.
| Geoloc | location (lat,lon) | derive | champ `geo_point` requis par Elasticsearch/Kibana.

## Transformations & checkpoints Data Quality
1. **Encodage prix**
	- Paris : colonne vide (100 % valeurs manquantes). A surveiller avec le donneur d'ordre (fichier source a corriger ou a croiser avec un autre export).
	- Lyon : valeurs numeriques (+/- correctes) mais 45,5 % manquantes; conserver en float et flagguer les `NaN` pour exclure des analyses de rendement.
	- Harmoniser en euros (`float`).

2. **Geolocalisation**
	- latitude/longitude valides (0 % manquants). Conversion float + arrondi a 6 decimales puis creation d'une chaine `"lat,lon"` → champ `location` (`geo_point`).

3. **Dates et reviews**
	- `last_review` / `reviews_per_month` manquants pour ~22 % (Paris) et ~19 % (Lyon). Conversion via `pd.to_datetime` (format ISO). Les `NaN` permettent d'identifier les annonces inactives.
	- `number_of_reviews` et `number_of_reviews_ltm` sont numeriques; coercition float/int.

4. **Minimum nights & disponibilite**
	- `minimum_nights` varie de 1 a 1 125 (Lyon). Appliquer une coerction numerique puis eventuellement clipper >365 pour eviter les valeurs aberrantes.
	- `availability_365` deja borné [0;365]; convertir en int.

5. **Champs texte / license**
	- `license` manquant sur 21 % (Paris) / 39 % (Lyon). Conserver brut pour analyses de conformite.
	- `name` contient des caracteres accentues → conserver en UTF-8 et mapper en `text` + sous-champ `keyword`.

6. **Colonnes inutiles**
	- `neighbourhood_group` (100 % vide) et autres colonnes non listées ci-dessus ne seront pas chargees.

7. **Ajout colonne source**
	- Pendant le nettoyage, ajouter `target_city` ("paris"/"lyon") pour faciliter les filtres et regroupements.

Ces ajustements garantissent la compatibilite avec l'index strict `airbnb-listings` et fournissent les indicateurs clefs attendus par les investisseurs.
