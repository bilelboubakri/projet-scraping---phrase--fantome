import pytest

from main import analyser
from src.loader import FormatError


def bloc(texte, type_="Bulletin officiel", debut="09:30", attributs='dir="ltr" lang="fr"'):
    """Mise en page inédite : un tableau."""
    return (f"<table><tr><td {attributs}>{texte}</td>"
            f"<td>{type_} · En vigueur · v13 · Z</td></tr><tr><td>"
            f'<time datetime="2026-10-12T{debut}:00Z"></time>'
            '<time datetime="2026-10-12T10:00:00Z"></time></td></tr></table>')


def lire(tmp_path, html):
    fichier = tmp_path / "c.html"
    fichier.write_text(html, encoding="utf-8")
    return analyser(fichier)


def instantane(contenu):
    return ('<h1>Instantané t</h1><header>Manche M · <time datetime="2026-10-12T09:30:00Z">'
            f"</time></header><main>{contenu}</main>")


@pytest.mark.parametrize("contenu, etat, texte", [
    (bloc("Les <em>cours</em>\u00a0 reprennent."), "trouvée", "Les cours reprennent."),
    (bloc("A") + bloc("A"), "trouvée", "A"),
    (bloc("A", type_="Démonstration"), "absente", None),
    (bloc("A", debut="09:31"), "absente", None),
])
def test_cas_inedits(tmp_path, contenu, etat, texte):
    resultat = lire(tmp_path, instantane(contenu))
    assert (resultat["etat"], resultat["texte"]) == (etat, texte)


@pytest.mark.parametrize("contenu", [
    bloc("A", attributs=""), bloc("A", type_="Inconnu")])
def test_format_non_reconnu(tmp_path, contenu):
    with pytest.raises(FormatError):
        lire(tmp_path, instantane(contenu))


def test_bulletin_en_direct(tmp_path):
    html = ('<div id="sec-bulletin" data-capture="ABC" data-observed="2026-12-23T08:23:34.641Z">'
            "<ul><li><b>Bulletin\n   officiel ·\n En vigueur · V-22960 ·\n B</b>"
            '<time datetime="2026-12-23T08:00:00Z"></time>'
            '<time datetime="2026-12-23T08:30:00Z"></time>'
            '<p><span dir="ltr" lang="fr"><span>Le</span> <span>destinataire <em>habite</em>'
            "</span> près du port.</span></p></li></ul></div>")
    assert lire(tmp_path, html)["texte"] == "Le destinataire habite près du port."
