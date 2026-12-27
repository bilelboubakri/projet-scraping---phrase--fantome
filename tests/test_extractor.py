import pytest

from main import RACINE, analyser

MAJ = "La page est mise à jour."
ATTENDU = {
    "01": ("trouvée", MAJ), "02": ("trouvée", MAJ),  # 02 : blocs inversés
    "03": ("absente", None), "04": ("ambiguë", None),
    "05": ("trouvée", MAJ), "06": ("trouvée", MAJ),  # 06 : fin exclue
    "07": ("trouvée", "Le guichet ouvre à midi."),
    "08": ("trouvée", "تفتح القاعة أبوابها بعد قليل."),
}


@pytest.mark.parametrize("nom", ATTENDU)
def test_instantane(nom):
    resultat = analyser(RACINE / "data" / "captures" / f"{nom}.html")
    assert (resultat["etat"], resultat["texte"]) == ATTENDU[nom]
