"""Construit la preuve : provenance de la phrase et motifs des rejets."""


def preuve(pub: dict) -> dict:
    fiche = {c: pub[c] for c in ("bloc", "version", "type", "statut", "texte")}
    fiche["validite"] = f"[{pub['debut'].isoformat()} ; {pub['fin'].isoformat()}["
    if pub["motifs"]:
        fiche["motifs_de_rejet"] = pub["motifs"]
    return fiche


def construire(capture: dict, etat: str, retenues: list, rejetees: list) -> dict:
    return {
        "etat": etat,
        "texte": retenues[0]["texte"] if etat == "trouvée" else None,
        "capture": capture["capture"],
        "manche": capture["manche"],
        "lecture": capture["lecture"].isoformat(),
        "sources": [preuve(p) for p in sorted(retenues, key=lambda p: p["bloc"])],
        "rejets": [preuve(p) for p in rejetees],
    }
