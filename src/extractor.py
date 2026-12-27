"""Repère les publications sans dépendre des balises, des classes ni de l'ordre."""
import re
import unicodedata

from .loader import FormatError, utc

ENTETE = re.compile(r"^(.+?)\s*·\s*(.+?)\s*·\s*([vV]-?\d+)\s*·\s*(\w+)$")


def normaliser(texte: str) -> str:
    """Règle du cahier : NFC, puis toute suite d'espaces devient une espace."""
    return " ".join(unicodedata.normalize("NFC", texte).split())


def lire_entete(bloc):
    """Cherche « type · statut · version · bloc », même coupé sur plusieurs lignes."""
    trouves = [m for e in bloc.find_all(True) if (m := ENTETE.match(normaliser(e.get_text())))]
    # Le plus court : un parent peut coller la phrase devant l'en-tête.
    return min(trouves, key=lambda m: len(m.string), default=None)


def extraire(zone) -> list[dict]:
    publications = []
    for contenu in zone.select("[dir][lang]"):  # le texte porte dir et lang
        bloc = contenu
        while bloc is not zone and len(bloc.find_all("time")) < 2:
            bloc = bloc.parent  # on remonte jusqu'aux deux dates de validité
        dates = bloc.find_all("time")
        entete = lire_entete(bloc)
        if len(dates) != 2 or len(bloc.select("[dir][lang]")) != 1 or not entete:
            raise FormatError("publication au format non reconnu")
        type_, statut, version, lettre = entete.groups()
        source = next((e["data-source"] for e in [bloc, bloc.parent, *bloc.find_all(True)]
                       if e.has_attr("data-source")), None)
        publications.append({
            "bloc": lettre, "version": version, "type": type_, "statut": statut,
            "source": source, "debut": utc(dates[0]["datetime"]),
            "fin": utc(dates[1]["datetime"]),
            "texte": normaliser(contenu.get_text()),  # aucun séparateur ajouté
        })
    # Une publication ignorée en silence donnerait un faux « absente ».
    if len(zone.find_all("time")) != 2 * len(publications):
        raise FormatError("des dates n'appartiennent à aucune publication reconnue")
    return publications
