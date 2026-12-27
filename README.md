# P6 · La Phrase fantôme

Retrouver la phrase officielle en vigueur dans une capture, avec sa preuve, et auditer
les faux blocages d'une règle anti-scraping. (Sécurité informatique, 3LI, 2026-2027)

## Installation et lancement (Windows, Python 3.10+)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python main.py extraire data/captures/01.html
    python main.py audit
    python -m pytest -v

## Organisation

- `src/loader.py` : lit le fichier, la manche et l'instant de lecture
- `src/extractor.py` : repère les publications et leur texte
- `src/version_resolver.py` : applique les règles et choisit l'état
- `src/evidence.py` : construit la preuve ; `src/reporter.py` : écrit le JSON
- `src/anti_scraping_audit.py` : audit, indépendant de l'extracteur
- `config/rules.json` : libellés et seuils

## Règles de reconnaissance (cahier de test)

Une publication est retenue si elle est officielle, hors archive, déjà publiée et valide à
la lecture (début inclus, fin exclue). La position et le numéro de version ne comptent pas.
Le texte est concaténé sans séparateur, normalisé en NFC, espaces réduits.

## Les trois états (exemples dans `results/`)

| État | Exemple | Justification |
|---|---|---|
| trouvée | 01.html | le bloc A est archivé ; seul le bloc B est valide |
| absente | 03.html | seule une archive expirée est présente |
| ambiguë | 04.html | B et C sont officiels et valides, avec deux textes différents |

Une capture illisible ou un libellé inconnu donne une erreur (code 2), pas un résultat.

## Bulletin en direct

Dans sa propre session : ouvrir « Autres publications », puis dans les outils de
développement (Elements) copier l'outerHTML de `#sec-bulletin` seulement, dans
`data/live/direct.html` (ignoré par Git). Lancer `python main.py extraire data/live/direct.html`.
Aucune automatisation, aucun appel d'API, aucun transfert de session.

## Audit des visites simulées (160 visites)

Règle : un contrôle réussi autorise ; sinon blocage au-delà de 12 vues en 60 s, ou au-delà
de 6 vues avec au moins 2 accès au leurre.

| Seuil de vues / leurres | Légitimes bloqués | Automatisés bloqués |
|---|---|---|
| 12 / 2 (règle fournie) | 10/120 = 8,3 % | 27/40 = 67,5 % |
| 10 / 2 | 13/120 = 10,8 % | 28/40 = 70 % |
| 16 / 2 | 0/120 = 0 % | 23/40 = 57,5 % |
| 16 / 1 | 0/120 = 0 % | 28/40 = 70 % |

Les 10 faux blocages sont des rechargements (`reload`). Monter à 16 les supprime mais laisse
passer 4 visites automatisées de plus. La ligne 16 / 1 est réglée sur ces mêmes traces :
c'est une piste, pas une preuve. 6 visites automatisées réussissent le contrôle et passent
quel que soit le seuil.

## Limites

- Chaque publication doit avoir un en-tête « type · statut · version · bloc », deux
  `<time datetime>` et un texte portant `dir` et `lang`.
- Aucune date de publication séparée dans les exemples : le début de validité est utilisé.
- Libellés français seulement ; en ajouter dans `rules.json` après les avoir observés.


