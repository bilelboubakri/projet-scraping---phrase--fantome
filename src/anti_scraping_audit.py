"""Audit des visites simulées. « truth » sert à évaluer, jamais à décider."""
import csv
from collections import Counter
from pathlib import Path


def bloque(v: dict, vues_max: int, vues_leurre: int, leurres_min: int) -> bool:
    if v["challenge_pass"] == "1":
        return False
    vues, leurres = int(v["views_60s"]), int(v["decoys_60s"])
    return vues > vues_max or (vues > vues_leurre and leurres >= leurres_min)


def taux(visites: list, classe: str, regle: dict) -> dict:
    groupe = [v for v in visites if v["truth"] == classe]
    n = sum(bloque(v, **regle) for v in groupe)
    pourcentage = round(100 * n / len(groupe), 1) if groupe else "non défini"
    return {"bloquees": n, "total": len(groupe), "pourcentage": pourcentage}


def auditer(chemin: Path, config: dict) -> dict:
    with Path(chemin).open(encoding="utf-8-sig", newline="") as fichier:
        visites = list(csv.DictReader(fichier))
    if any(v["truth"] not in ("legitimate", "automated") for v in visites):
        raise ValueError("valeur inconnue dans la colonne truth")
    regle = config["regle"]
    return {
        "visites": len(visites),
        "accord_decision": sum(bloque(v, **regle) == (v.get("decision") == "block")
                               for v in visites),
        "comparaisons": [{"regle": r,
                          "legitimes": taux(visites, "legitimate", r),
                          "automatisees": taux(visites, "automated", r)}
                         for r in [regle, *config["variantes"]]],
        "faux_blocages_par_scenario": dict(Counter(
            v["scenario"] for v in visites
            if v["truth"] == "legitimate" and bloque(v, **regle))),
    }
