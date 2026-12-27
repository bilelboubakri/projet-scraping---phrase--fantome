"""Applique les règles officielles : trouvée, absente ou ambiguë."""
from .loader import FormatError


def motifs_de_rejet(pub: dict, lecture, regles: dict) -> list[str]:
    if pub["type"] not in regles["types_officiels"] + regles["types_exclus"]:
        raise FormatError(f"type inconnu « {pub['type']} » : à ajouter dans rules.json")
    motifs = []
    if pub["type"] in regles["types_exclus"] or pub["source"] not in (None, "official"):
        motifs.append("publication non officielle")
    if pub["statut"] in regles["statuts_exclus"]:
        motifs.append(f"statut {pub['statut']}")
    if lecture < pub["debut"]:  # sans date de publication : début de validité
        motifs.append("pas encore publiée")
    if lecture >= pub["fin"]:
        motifs.append("validité terminée (fin exclue)")
    return motifs


def resoudre(publications: list[dict], lecture, regles: dict):
    retenues, rejetees = [], []
    for pub in publications:  # ni la position ni la version ne départagent
        motifs = motifs_de_rejet(pub, lecture, regles)
        (rejetees if motifs else retenues).append({**pub, "motifs": motifs})
    textes = {p["texte"] for p in retenues}
    etat = "absente" if not textes else "trouvée" if len(textes) == 1 else "ambiguë"
    return etat, retenues, rejetees
