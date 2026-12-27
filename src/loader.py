"""Lit une capture : zone à analyser, références et instant de lecture."""
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup


class FormatError(ValueError):
    """La capture ne permet pas de décider : on le signale au lieu d'inventer."""


def utc(texte: str) -> datetime:
    return datetime.fromisoformat(texte.replace("Z", "+00:00"))


def charger(chemin: Path) -> dict:
    soup = BeautifulSoup(Path(chemin).read_text(encoding="utf-8-sig"), "html.parser")
    zone = soup.select_one("#sec-bulletin")
    if zone:  # bulletin en direct : seule zone autorisée
        capture = manche = zone.get("data-capture")
        lu = zone.get("data-observed")
    else:  # instantané d'entraînement
        titre = soup.find("h1")
        entete = next((h for h in soup.find_all("header")
                       if h.get_text().strip().startswith("Manche")), None)
        if not (titre and entete and entete.time and soup.main):
            raise FormatError("titre, en-tête de manche ou contenu introuvable")
        capture, manche = titre.get_text().split()[-1], entete.get_text().split()[1]
        lu, zone = entete.time.get("datetime"), soup.main
    if not (manche and lu):
        raise FormatError("référence de manche ou instant de lecture absent")
    return {"zone": zone, "capture": capture, "manche": manche, "lecture": utc(lu)}
