"""Test de fumée de l'interface (hors écran) : ouvre chaque écran et chaque formulaire.
Ignoré si PySide6 ou MySQL sont indisponibles. Échoue si une exception ou une boîte d'erreur inattendue survient."""
import os
import sys
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication, QMessageBox
from database.connexion import ouvrir
from models.utilisateur import Utilisateur
from services import auth


@pytest.fixture()
def contexte(monkeypatch):
    try:
        ouvrir("vendeur").close()
    except Exception:
        pytest.skip("MySQL indisponible")
    app = QApplication.instance() or QApplication([])
    from ui.theme import generer_qss
    app.setStyleSheet(generer_qss())
    boites, exceptions = [], []
    for nom in ("critical", "warning", "information"):
        monkeypatch.setattr(QMessageBox, nom, staticmethod(lambda *a, _n=nom, **k: boites.append((_n, a[1:3]))))
    monkeypatch.setattr(sys, "excepthook", lambda t, v, tb: exceptions.append(v))
    from ui.fenetre_principale import FenetrePrincipale
    monkeypatch.setattr(FenetrePrincipale, "_alerte_demarrage", lambda self: None)
    yield app, boites, exceptions
    auth.definir_utilisateur(None)


@pytest.mark.parametrize("role", ["admin", "gestionnaire"])
def test_tous_les_ecrans_s_ouvrent(contexte, role):
    app, boites, exceptions = contexte
    from ui.fenetre_principale import FenetrePrincipale
    u = Utilisateur(1, "test", role, False)
    auth.definir_utilisateur(u)
    fen = FenetrePrincipale(u)
    fen.show()
    for i in range(fen.pages.count()):
        fen.pages.setCurrentIndex(i)
        app.processEvents()
        fen.grab()  # force le dessin (boutons animés, graphiques)
    fen.close()
    assert not exceptions, exceptions
    assert not boites, boites


def test_tous_les_formulaires_s_ouvrent(contexte):
    app, boites, exceptions = contexte
    auth.definir_utilisateur(Utilisateur(1, "test", "admin", False))
    import datetime
    from ui.caisse import DialogVenteReussie
    from ui.form_article import DialogArticle
    from ui.utilisateurs import DialogUtilisateur
    article = {"id": 1, "nom": "X", "categorie": "Jean", "taille": "M", "couleur": "Noir", "marque": "Y",
               "prix_achat_min": 1, "prix_achat_max": 3, "prix_achat_reel": 2, "prix_vente": 5, "quantite_stock": 4}
    compte = {"id": 2, "nom_utilisateur": "vendeur1", "role": "gestionnaire", "actif": 1, "doit_changer_mdp": 1}
    recu = {"id": 1, "date_heure": datetime.datetime.now(), "total": 5, "nb_articles": 1,
            "lignes": [{"nom": "X", "taille": "M", "couleur": "Noir", "quantite": 1, "prix_unitaire": 5}]}
    dialogues = [DialogArticle(None), DialogArticle(None, article), DialogUtilisateur(None, "creer"),
                 DialogUtilisateur(None, "modifier", compte), DialogUtilisateur(None, "mdp", compte),
                 DialogVenteReussie(None, recu)]
    for d in dialogues:
        d.show()
        app.processEvents()
        d.grab()
        d.close()
    assert not exceptions, exceptions


def test_composants_animes_se_dessinent(contexte):
    app, boites, exceptions = contexte
    from ui.animations import BoutonAnime, CocheAnimee
    from ui.login import LoginDialog
    from ui.marque import Avatar, Logo, PanneauMarque
    widgets = []
    for props in ({}, {"role": "accent"}, {"role": "danger"}, {"chip": True}, {"menu": True}):
        for etat in ("normal", "coche", "inactif"):
            b = BoutonAnime(" Essai")
            b.setCheckable(True)
            for k, v in props.items():
                b.setProperty(k, v)
            b.setChecked(etat == "coche")
            b.setEnabled(etat != "inactif")
            widgets.append(b)
    widgets += [CocheAnimee(), Logo(), Avatar("admin"), PanneauMarque(), LoginDialog()]
    for w in widgets:
        w.show()
        app.processEvents()
        w.grab()
        w.close()
    assert not exceptions, exceptions
