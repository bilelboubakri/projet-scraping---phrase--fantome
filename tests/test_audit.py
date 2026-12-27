from main import RACINE, REGLES
from src.anti_scraping_audit import auditer, bloque

CONFIG = REGLES["audit"]


def visite(vues, leurres=0, controle=0):
    return {"views_60s": str(vues), "decoys_60s": str(leurres), "challenge_pass": str(controle)}


def test_seuils_stricts():
    regle = CONFIG["regle"]
    assert not bloque(visite(12), **regle) and bloque(visite(13), **regle)
    assert not bloque(visite(6, 2), **regle) and bloque(visite(7, 2), **regle)
    assert not bloque(visite(99, 9, 1), **regle)


def test_traces_fournies():
    resultat = auditer(RACINE / "data" / "logs" / "visites.csv", CONFIG)
    officielle = resultat["comparaisons"][0]
    assert officielle["legitimes"] == {"bloquees": 10, "total": 120, "pourcentage": 8.3}
    assert officielle["automatisees"] == {"bloquees": 27, "total": 40, "pourcentage": 67.5}
    assert resultat["accord_decision"] == 160


def test_denominateur_nul(tmp_path):
    fichier = tmp_path / "v.csv"
    fichier.write_text("truth,scenario,views_60s,decoys_60s,challenge_pass\n"
                       "legitimate,x,1,0,0\n", encoding="utf-8")
    officielle = auditer(fichier, CONFIG)["comparaisons"][0]
    assert officielle["automatisees"]["pourcentage"] == "non défini"
