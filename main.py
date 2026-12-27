"""python main.py extraire FICHIER.html   |   python main.py audit [FICHIER.csv]"""
import argparse
import json
import logging
import sys
from pathlib import Path

from src.anti_scraping_audit import auditer
from src.evidence import construire
from src.extractor import extraire
from src.loader import charger
from src.reporter import publier
from src.version_resolver import resoudre

RACINE = Path(__file__).parent
REGLES = json.loads((RACINE / "config" / "rules.json").read_text(encoding="utf-8"))


def analyser(chemin: Path) -> dict:
    capture = charger(chemin)
    publications = extraire(capture["zone"])
    logging.info("%d publication(s) lue(s) dans %s", len(publications), Path(chemin).name)
    return construire(capture, *resoudre(publications, capture["lecture"], REGLES))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # arabe sous Windows
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="P6 · La Phrase fantôme")
    parser.add_argument("commande", choices=["extraire", "audit"])
    parser.add_argument("fichier", type=Path, nargs="?")
    parser.add_argument("--sortie", type=Path, help="fichier JSON à écrire")
    args = parser.parse_args()
    if args.commande == "extraire" and not args.fichier:
        parser.error("indiquez le fichier HTML à analyser")
    try:
        if args.commande == "audit":
            chemin = args.fichier or RACINE / "data" / "logs" / "visites.csv"
            resultat = auditer(chemin, REGLES["audit"])
        else:
            resultat = analyser(args.fichier)
    except (OSError, ValueError, KeyError) as erreur:
        logging.error("Analyse impossible : %s", erreur)
        return 2
    publier(resultat, args.sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
