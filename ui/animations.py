"""Animations et composants animés : boutons, pile de pages, compteurs, coche, ombres, fondu des fenêtres.
Toutes les animations peuvent être désactivées (Paramètres) : l'état final est alors appliqué immédiatement."""
import math
from PySide6.QtCore import (QEasingCurve, QEvent, QObject, QPointF, QPropertyAnimation, QRectF, QSettings, QSize, Qt,
                            QTimer, QVariantAnimation)
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QDialog, QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QPushButton,
                               QStackedWidget, QWidget)
from ui.theme import RAYON, jetons, melanger

_actives = None


def animations_actives() -> bool:
    global _actives
    if _actives is None:
        _actives = QSettings("StyleShop", "PortBouet").value("animations", True, type=bool)
    return _actives


def definir_animations(oui: bool) -> None:
    global _actives
    _actives = bool(oui)
    QSettings("StyleShop", "PortBouet").setValue("animations", _actives)


def _couleur(h: str, alpha: float = 1.0) -> QColor:
    c = QColor(h)
    c.setAlpha(max(0, min(255, int(255 * alpha))))
    return c


def ombre(widget: QWidget, flou: int = 24, dy: int = 6, alpha: int = 45) -> QGraphicsDropShadowEffect:
    e = QGraphicsDropShadowEffect(widget)
    e.setBlurRadius(flou)
    e.setOffset(0, dy)
    e.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(e)
    return e


def animer_valeur(parent: QWidget, depart: float, arrivee: float, appliquer, duree: int = 600, cle: str = "v") -> None:
    """Fait défiler un nombre de `depart` à `arrivee` (compteur). `appliquer(entier)` met l'affichage à jour."""
    nom = "_anim_" + cle
    ancienne = getattr(parent, nom, None)
    if ancienne is not None:
        ancienne.stop()
    if not animations_actives() or depart == arrivee or not parent.isVisible():
        appliquer(arrivee)
        return
    a = QVariantAnimation(parent)
    a.setStartValue(float(depart))
    a.setEndValue(float(arrivee))
    a.setDuration(duree)
    a.setEasingCurve(QEasingCurve.OutCubic)
    a.valueChanged.connect(lambda v: appliquer(round(v)))
    a.finished.connect(lambda: appliquer(arrivee))
    setattr(parent, nom, a)
    a.start()


class BoutonAnime(QPushButton):
    """Bouton dessiné à la main : survol et sélection animés (150 ms), focus clavier visible.
    Le style dépend des propriétés : role='accent'|'danger', menu=True (menu latéral), chip=True (pastille)."""
    def __init__(self, *args):
        super().__init__(*args)
        self.setAttribute(Qt.WA_Hover, True)
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(20, 20))
        self._survol = 0.0
        self._coche = 0.0
        self._clavier = False
        self._ico_coche = None
        self._a_survol = QVariantAnimation(self)
        self._a_survol.setDuration(150)
        self._a_survol.valueChanged.connect(self._maj_survol)
        self._a_coche = QVariantAnimation(self)
        self._a_coche.setDuration(200)
        self._a_coche.valueChanged.connect(self._maj_coche)
        self.toggled.connect(self._vers_coche)

    def definir_icone_coche(self, icone) -> None:
        """Icône affichée quand le bouton de menu est sélectionné (fondu enchaîné)."""
        self._ico_coche = icone

    # --- états animés ---
    def _maj_survol(self, v):
        self._survol = float(v)
        self.update()

    def _maj_coche(self, v):
        self._coche = float(v)
        self.update()

    def _vers(self, anim: QVariantAnimation, actuel: float, cible: float, attribut: str):
        anim.stop()
        if not animations_actives() or not self.isVisible():
            setattr(self, attribut, cible)
            self.update()
            return
        anim.setStartValue(actuel)
        anim.setEndValue(cible)
        anim.start()

    def _vers_coche(self, on: bool):
        self._vers(self._a_coche, self._coche, 1.0 if on else 0.0, "_coche")

    def showEvent(self, e):
        super().showEvent(e)
        self._coche = 1.0 if self.isChecked() else 0.0

    def event(self, e):
        if e.type() == QEvent.HoverEnter:
            self._vers(self._a_survol, self._survol, 1.0, "_survol")
        elif e.type() == QEvent.HoverLeave:
            self._vers(self._a_survol, self._survol, 0.0, "_survol")
        return super().event(e)

    def focusInEvent(self, e):
        self._clavier = e.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason, Qt.ShortcutFocusReason)
        super().focusInEvent(e)
        self.update()

    def focusOutEvent(self, e):
        self._clavier = False
        super().focusOutEvent(e)
        self.update()

    # --- dessin ---
    def _degrade(self, r: QRectF, t: dict, alpha: float = 1.0) -> QLinearGradient:
        g = QLinearGradient(r.topLeft(), r.topRight())
        g.setColorAt(0.0, _couleur(t["accent"], alpha))
        g.setColorAt(1.0, _couleur(t["accent2"], alpha))
        return g

    def paintEvent(self, _):
        t = jetons()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        menu, chip, role = bool(self.property("menu")), bool(self.property("chip")), self.property("role")
        actif = self.isEnabled()
        h = self._survol if actif else 0.0
        c = self._coche
        rayon = r.height() / 2 if chip else RAYON
        forme = QPainterPath()
        forme.addRoundedRect(r, rayon, rayon)
        couleur_texte, gras, anneau = t["texte"], False, t["accent_fort"]

        if not actif:
            p.fillPath(forme, QColor(t["bordure"]))
            couleur_texte = t["texte2"]
        elif menu:
            p.fillPath(forme, _couleur("#FFFFFF", 0.14 * h))  # voile au survol
            if c > 0:
                p.fillPath(forme, self._degrade(r, t, c))
            couleur_texte = melanger(t["texte_primaire"], t["texte_accent"], c)
            gras, anneau = c > 0.5, t["texte_primaire"]
        elif role in ("accent", "danger") or (chip and c > 0):
            if role == "danger":
                p.fillPath(forme, QColor(t["danger"]))
            else:
                if chip:  # pastille : fond neutre puis dégradé qui apparaît
                    p.fillPath(forme, QColor(t["carte"]))
                p.fillPath(forme, self._degrade(r, t, 1.0 if role == "accent" else c))
            p.fillPath(forme, _couleur("#FFFFFF", 0.16 * h))
            if self.isDown():
                p.fillPath(forme, _couleur("#000000", 0.18))
            couleur_texte, gras, anneau = (t["texte_danger"] if role == "danger" else t["texte_accent"]), True, t["texte"]
        else:  # bouton neutre (ou pastille non sélectionnée)
            p.fillPath(forme, QColor(melanger(t["carte"], t["accent"], 0.08 * h)))
            p.setPen(QPen(QColor(melanger(t["bordure"], t["accent_fort"], h)), 1.5))
            p.drawPath(forme)
            if self.isDown():
                p.fillPath(forme, _couleur("#000000", 0.06))

        # contenu : icône + texte
        texte = self.text().strip()
        taille = self.iconSize().width()
        a_icone = not self.icon().isNull()
        police = QFont(self.font())
        police.setBold(gras)
        fm = QFontMetrics(police)
        espace = 8 if (a_icone and texte) else 0
        dispo = int(r.width() - 24 - (taille + espace if a_icone else 0))
        texte = fm.elidedText(texte, Qt.ElideRight, max(dispo, 10)) if texte else ""
        largeur = (taille if a_icone else 0) + espace + (fm.horizontalAdvance(texte) if texte else 0)
        x = r.left() + 16 if menu else r.center().x() - largeur / 2
        cy = r.center().y()
        if a_icone:
            if menu and self._ico_coche is not None and c > 0:
                p.setOpacity(1.0 - c)
                p.drawPixmap(int(x), int(cy - taille / 2), self.icon().pixmap(QSize(taille, taille)))
                p.setOpacity(c)
                p.drawPixmap(int(x), int(cy - taille / 2), self._ico_coche.pixmap(QSize(taille, taille)))
                p.setOpacity(1.0)
            else:
                mode = self.icon().pixmap(QSize(taille, taille))
                p.drawPixmap(int(x), int(cy - taille / 2), mode)
            x += taille + espace
        if texte:
            p.setFont(police)
            p.setPen(QColor(couleur_texte))
            p.drawText(QRectF(x, r.top(), fm.horizontalAdvance(texte) + 2, r.height()),
                       Qt.AlignVCenter | Qt.AlignLeft, texte)
        if self.hasFocus() and self._clavier:  # focus clavier toujours visible
            p.setPen(QPen(QColor(anneau), 2))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), rayon, rayon)


class PilePages(QStackedWidget):
    """Pile d'écrans avec fondu de 200 ms au changement de page."""
    def setCurrentIndex(self, index: int) -> None:
        ancien = self.currentIndex()
        super().setCurrentIndex(index)
        page = self.currentWidget()
        if page is None or index == ancien or not self.isVisible() or not animations_actives():
            return
        effet = QGraphicsOpacityEffect(page)
        page.setGraphicsEffect(effet)
        a = QPropertyAnimation(effet, b"opacity", page)
        a.setDuration(200)
        a.setStartValue(0.0)
        a.setEndValue(1.0)
        a.setEasingCurve(QEasingCurve.OutCubic)
        a.finished.connect(lambda: page.setGraphicsEffect(None))
        a.start()


class CocheAnimee(QWidget):
    """Cercle vert qui apparaît puis coche tracée (confirmation de vente)."""
    def __init__(self, taille: int = 96):
        super().__init__()
        self.setFixedSize(taille, taille)
        self._p = 0.0
        self._a = QVariantAnimation(self)
        self._a.setDuration(800)
        self._a.setStartValue(0.0)
        self._a.setEndValue(1.0)
        self._a.valueChanged.connect(self._maj)

    def _maj(self, v):
        self._p = float(v)
        self.update()

    def demarrer(self):
        if not animations_actives():
            self._p = 1.0
            self.update()
            return
        self._a.start()

    def paintEvent(self, _):
        t = jetons()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = min(self.width(), self.height())
        c = QPointF(self.width() / 2, self.height() / 2)
        R = s / 2 - 4
        echelle = QEasingCurve(QEasingCurve.OutBack).valueForProgress(min(1.0, self._p / 0.45))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t["succes"]))
        p.drawEllipse(c, R * echelle, R * echelle)
        pk = max(0.0, (self._p - 0.45) / 0.55)
        if pk <= 0:
            return
        a = QPointF(c.x() - R * 0.42, c.y() + R * 0.02)
        b = QPointF(c.x() - R * 0.10, c.y() + R * 0.34)
        d = QPointF(c.x() + R * 0.46, c.y() - R * 0.28)
        l1, l2 = math.dist((a.x(), a.y()), (b.x(), b.y())), math.dist((b.x(), b.y()), (d.x(), d.y()))
        reste = pk * (l1 + l2)
        chemin = QPainterPath(a)
        if reste <= l1:
            f = reste / l1
            chemin.lineTo(QPointF(a.x() + (b.x() - a.x()) * f, a.y() + (b.y() - a.y()) * f))
        else:
            f = (reste - l1) / l2
            chemin.lineTo(b)
            chemin.lineTo(QPointF(b.x() + (d.x() - b.x()) * f, b.y() + (d.y() - b.y()) * f))
        p.setPen(QPen(QColor(t["texte_succes"]), s * 0.075, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(Qt.NoBrush)
        p.drawPath(chemin)


class FiltreApplication(QObject):
    """Fondu de 180 ms à l'ouverture de chaque fenêtre de dialogue."""
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Show and isinstance(obj, QDialog) and obj.isWindow() and animations_actives():
            if not obj.property("_fondu"):
                obj.setProperty("_fondu", True)
                obj.setWindowOpacity(0.0)
                a = QPropertyAnimation(obj, b"windowOpacity", obj)
                a.setDuration(180)
                a.setStartValue(0.0)
                a.setEndValue(1.0)
                a.setEasingCurve(QEasingCurve.OutCubic)
                a.start()
        return False


def installer_animations(app) -> FiltreApplication:
    f = FiltreApplication(app)
    app.installEventFilter(f)
    return f
