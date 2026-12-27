"""Affiche le résultat en JSON et l'enregistre si demandé."""
import json
from pathlib import Path


def publier(resultat: dict, sortie: Path | None = None) -> None:
    texte = json.dumps(resultat, ensure_ascii=False, indent=2)
    if sortie:
        sortie.parent.mkdir(parents=True, exist_ok=True)
        sortie.write_text(texte + "\n", encoding="utf-8")
    print(texte)
