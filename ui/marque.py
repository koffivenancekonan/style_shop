"""Éléments de marque : logo, avatar et panneau d'accueil animé."""
import math
from PySide6.QtCore import QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QRadialGradient
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from ui.animations import animations_actives
from ui.theme import jetons, melanger


def _degrade(r: QRectF, t: dict, vertical=False) -> QLinearGradient:
    g = QLinearGradient(r.topLeft(), r.bottomRight() if not vertical else r.bottomLeft())
    g.setColorAt(0.0, QColor(t["accent"]))
    g.setColorAt(1.0, QColor(t["accent2"]))
    return g


class Logo(QWidget):
    """Monogramme « SS » sur carré arrondi en dégradé."""
    def __init__(self, taille: int = 44):
        super().__init__()
        self.setFixedSize(taille, taille)

    def paintEvent(self, _):
        t = jetons()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        p.setPen(Qt.NoPen)
        p.setBrush(_degrade(r, t))
        p.drawRoundedRect(r, r.width() * 0.28, r.width() * 0.28)
        f = QFont("Rubik")
        f.setBold(True)
        f.setPixelSize(int(r.height() * 0.42))
        p.setFont(f)
        p.setPen(QColor(t["texte_accent"]))
        p.drawText(r, Qt.AlignCenter, "SS")


class Avatar(QWidget):
    """Pastille ronde avec l'initiale de l'utilisateur."""
    def __init__(self, nom: str, taille: int = 40):
        super().__init__()
        self.setFixedSize(taille, taille)
        self._initiale = (nom.strip()[:1] or "?").upper()

    def paintEvent(self, _):
        t = jetons()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        p.setPen(Qt.NoPen)
        p.setBrush(_degrade(r, t))
        p.drawEllipse(r)
        f = QFont("Rubik")
        f.setBold(True)
        f.setPixelSize(int(r.height() * 0.45))
        p.setFont(f)
        p.setPen(QColor(t["texte_accent"]))
        p.drawText(r, Qt.AlignCenter, self._initiale)


class PanneauMarque(QWidget):
    """Panneau de l'écran de connexion : fond sombre, grandes lueurs dorées qui se déplacent, pulsent et changent de teinte."""
    def __init__(self):
        super().__init__()
        self.setMinimumWidth(380)
        self._phase = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(2 * math.pi)
        self._anim.setDuration(12000)  # un tour complet ; boucle sans à-coup (fréquences entières)
        self._anim.setLoopCount(-1)
        self._anim.valueChanged.connect(self._maj)
        t = jetons()
        v = QVBoxLayout(self)
        v.setContentsMargins(40, 44, 40, 40)
        v.setSpacing(6)
        v.addWidget(Logo(64), 0, Qt.AlignLeft)
        v.addSpacing(18)
        for texte, style in (
            ("STYLE SHOP", f"font-family: Rubik, 'Segoe UI'; font-size: 34px; font-weight: 700; color: {t['texte_primaire']};"),
            ("PORT-BOUËT", f"font-family: Rubik, 'Segoe UI'; font-size: 18px; font-weight: 500; color: {t['menu_texte2']}; letter-spacing: 4px;"),
        ):
            l = QLabel(texte)
            l.setStyleSheet(style)
            v.addWidget(l)
        v.addStretch(1)
        acc = QLabel("Votre stock, vos ventes et vos bénéfices,\ntout au même endroit.")
        acc.setStyleSheet(f"font-size: 16px; color: {t['menu_texte2']};")
        v.addWidget(acc)

    def _maj(self, v):
        self._phase = float(v)
        self.update()

    def showEvent(self, e):
        super().showEvent(e)
        if animations_actives():
            self._anim.start()

    def hideEvent(self, e):
        self._anim.stop()
        super().hideEvent(e)

    def paintEvent(self, _):
        t = jetons()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        fond = QLinearGradient(r.topLeft(), r.bottomRight())
        fond.setColorAt(0.0, QColor(t["menu_debut"]))
        fond.setColorAt(1.0, QColor(t["menu_fin"]))
        p.fillRect(r, fond)
        w, h, f = r.width(), r.height(), self._phase
        u = min(w, h)
        # (centre x, centre y, rayon, couleur A, couleur B, opacité) : chaque lueur a son propre trajet,
        # sa pulsation et un fondu entre deux teintes dorées
        lueurs = (
            (w * (0.30 + 0.24 * math.sin(f)), h * (0.30 + 0.20 * math.cos(2 * f)),
             u * (0.50 + 0.06 * math.sin(2 * f)), t["accent"], t["accent2"], 120),
            (w * (0.72 + 0.22 * math.cos(f + 1)), h * (0.70 + 0.22 * math.sin(2 * f + 2)),
             u * (0.60 + 0.07 * math.cos(f)), t["accent2"], t["accent"], 95),
            (w * (0.50 + 0.30 * math.sin(2 * f + 2)), h * (0.50 + 0.26 * math.cos(f + 1)),
             u * (0.34 + 0.05 * math.sin(3 * f)), t["accent"], "#FFF1C2", 85),
        )
        for i, (cx, cy, rayon, ca, cb, alpha) in enumerate(lueurs):
            mix = 0.5 + 0.5 * math.sin(f + i * 2.1)
            alpha = int(alpha * (0.78 + 0.22 * math.sin(2 * f + i)))
            g = QRadialGradient(QPointF(cx, cy), rayon)
            c1 = QColor(melanger(ca, cb, mix))
            c2 = QColor(c1)
            c1.setAlpha(alpha)
            c2.setAlpha(0)
            g.setColorAt(0.0, c1)
            g.setColorAt(1.0, c2)
            p.setPen(Qt.NoPen)
            p.setBrush(g)
            p.drawEllipse(QPointF(cx, cy), rayon, rayon)