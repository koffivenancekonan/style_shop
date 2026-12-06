"""Fenêtre principale : menu latéral animé (icône + texte) filtré selon le rôle, en-tête d'accueil, pages en fondu."""
from datetime import datetime
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                               QVBoxLayout, QWidget)
from database.connexion import ErreurBaseDeDonnees
from services import articles
from ui.animations import BoutonAnime, PilePages
from ui.caisse import PageCaisse
from ui.catalogue import PageCatalogue
from ui.dashboard import PageDashboard
from ui.icons import icone
from ui.marque import Avatar, Logo
from ui.parametres import PageParametres
from ui.stock import PageStock
from ui.theme import jetons
from ui.utilisateurs import PageUtilisateurs

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]


def date_en_francais(d: datetime) -> str:
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year}"


class FenetrePrincipale(QMainWindow):
    deconnexion = Signal()

    def __init__(self, utilisateur):
        super().__init__()
        self.u = utilisateur
        self.deconnecte = False
        self.recharger = False
        self.setWindowTitle("STYLE SHOP PORT-BOUËT")
        self.setMinimumSize(1024, 700)  # redimensionnable, sans défilement horizontal
        t = jetons()

        if utilisateur.est_admin:
            self.page_parametres = PageParametres(utilisateur)
            self.page_parametres.theme_change.connect(self._recharger_theme)
            entrees = [("Caisse", "caisse", PageCaisse()),
                       ("Catalogue", "catalogue", PageCatalogue()),
                       ("Tableau de bord", "dashboard", PageDashboard()),
                       ("Utilisateurs", "utilisateurs", PageUtilisateurs()),
                       ("Paramètres", "parametres", self.page_parametres)]
        else:  # gestionnaire : Caisse et Stock uniquement
            entrees = [("Caisse", "caisse", PageCaisse()),
                       ("Stock", "stock", PageStock())]

        # ----- Menu latéral -----
        menu = QFrame()
        menu.setObjectName("menu")
        menu.setFixedWidth(256)
        ml = QVBoxLayout(menu)
        ml.setContentsMargins(14, 22, 14, 16)
        ml.setSpacing(6)
        marque = QHBoxLayout()
        marque.setSpacing(12)
        marque.addWidget(Logo(44))
        nom = QLabel("STYLE SHOP\nPORT-BOUËT")
        nom.setStyleSheet("font-family: Rubik, 'Segoe UI'; font-size: 15px; font-weight: 700;")
        marque.addWidget(nom, 1)
        ml.addLayout(marque)
        ml.addSpacing(22)

        self.pages = PilePages()
        groupe = QButtonGroup(self)
        groupe.setExclusive(True)
        for i, (libelle, ico, page) in enumerate(entrees):
            b = BoutonAnime(" " + libelle)
            b.setProperty("menu", True)
            b.setCheckable(True)
            b.setIcon(icone(ico, t["texte_primaire"], 20))
            b.definir_icone_coche(icone(ico, t["texte_accent"], 20))
            b.setAccessibleName(libelle)
            b.setToolTip(f"Ouvrir : {libelle}")
            groupe.addButton(b, i)
            ml.addWidget(b)
            self.pages.addWidget(page)
        groupe.button(0).setChecked(True)
        groupe.idClicked.connect(self.pages.setCurrentIndex)
        ml.addStretch(1)

        bas = QHBoxLayout()
        bas.setSpacing(10)
        bas.addWidget(Avatar(utilisateur.nom_utilisateur, 40))
        infos = QVBoxLayout()
        infos.setSpacing(0)
        u_nom = QLabel(utilisateur.nom_utilisateur)
        u_nom.setStyleSheet("font-weight: 700;")
        u_role = QLabel("Administrateur" if utilisateur.est_admin else "Gestionnaire")
        u_role.setProperty("role", "aide")
        infos.addWidget(u_nom)
        infos.addWidget(u_role)
        bas.addLayout(infos, 1)
        ml.addLayout(bas)
        out = BoutonAnime(" Déconnexion")
        out.setProperty("menu", True)
        out.setIcon(icone("deconnexion", t["texte_primaire"], 20))
        out.setAccessibleName("Déconnexion")
        out.setToolTip("Se déconnecter")
        out.clicked.connect(self._se_deconnecter)
        ml.addWidget(out)

        # ----- En-tête d'accueil + pages -----
        entete = QFrame()
        entete.setObjectName("entete")
        entete.setFixedHeight(72)
        el = QHBoxLayout(entete)
        el.setContentsMargins(24, 8, 24, 8)
        txt = QVBoxLayout()
        txt.setSpacing(0)
        maintenant = datetime.now()
        salut = "Bonsoir" if maintenant.hour >= 18 else "Bonjour"
        bonjour = QLabel(f"{salut}, {utilisateur.nom_utilisateur}")
        bonjour.setProperty("role", "section")
        date = QLabel(date_en_francais(maintenant))
        date.setProperty("role", "aide")
        txt.addWidget(bonjour)
        txt.addWidget(date)
        el.addLayout(txt, 1)
        badge = QLabel("Administrateur" if utilisateur.est_admin else "Gestionnaire")
        badge.setProperty("role", "badge")
        el.addWidget(badge)

        droite = QWidget()
        dl = QVBoxLayout(droite)
        dl.setContentsMargins(0, 0, 0, 0)
        dl.setSpacing(0)
        dl.addWidget(entete)
        dl.addWidget(self.pages, 1)

        centre = QWidget()
        cl = QHBoxLayout(centre)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        cl.addWidget(menu)
        cl.addWidget(droite, 1)
        self.setCentralWidget(centre)

        if utilisateur.est_admin:
            QTimer.singleShot(400, self._alerte_demarrage)

    def _alerte_demarrage(self):
        """Module 4 : nombre d'articles en stock faible au démarrage de l'administrateur."""
        try:
            n = articles.nb_stock_faible()
        except ErreurBaseDeDonnees:
            return
        if n > 0:
            QMessageBox.warning(self, "Stock faible",
                f"{n} article{'s sont' if n > 1 else ' est'} en stock faible ou épuisé{'s' if n > 1 else ''}. "
                "Ouvrez le Catalogue pour les voir (lignes en rouge).")

    def _recharger_theme(self):
        self.recharger = True
        self.close()

    def _se_deconnecter(self):
        self.deconnecte = True
        self.close()
