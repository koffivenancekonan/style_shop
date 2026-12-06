"""Jetons de couleurs (clair/sombre), outils de couleur et feuille de style QSS. Aucune couleur écrite ailleurs."""

CLAIR = {
    "fond": "#FAF8F3", "carte": "#FFFFFF", "bordure": "#E7E0D0", "survol": "#F4EEDC",
    "texte": "#16130D", "texte2": "#5E5646",
    "primaire": "#121110", "texte_primaire": "#FFFFFF", "menu_debut": "#121110", "menu_fin": "#1C1A15",
    "menu_texte2": "#CFC6B0",
    "accent": "#C9A227", "accent2": "#D6B545", "accent_fort": "#7A5C00", "texte_accent": "#16130D",
    "succes": "#15803D", "texte_succes": "#FFFFFF", "avertissement": "#B45309",
    "danger": "#B91C1C", "texte_danger": "#FFFFFF",
    "stock_faible_fond": "#FEE2E2", "stock_faible_texte": "#7F1D1D",
}
SOMBRE = {
    "fond": "#0C0B09", "carte": "#161410", "bordure": "#2E2A20", "survol": "#211D14",
    "texte": "#F5F1E6", "texte2": "#B3A98F",
    "primaire": "#050504", "texte_primaire": "#FFFFFF", "menu_debut": "#050504", "menu_fin": "#100F0B",
    "menu_texte2": "#B3A98F",
    "accent": "#D4AF37", "accent2": "#E0BE55", "accent_fort": "#D4AF37", "texte_accent": "#16130D",
    "succes": "#4ADE80", "texte_succes": "#16130D", "avertissement": "#FBBF24",
    "danger": "#F87171", "texte_danger": "#16130D",
    "stock_faible_fond": "#450A0A", "stock_faible_texte": "#FECACA",
}
RAYON = 12  # px
_actuel = CLAIR


# ---------- Outils de couleur (Python pur, testables) ----------
def _rgb(h: str):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def melanger(a: str, b: str, f: float) -> str:
    """Mélange deux couleurs hexadécimales (f = 0 : a, f = 1 : b)."""
    ra, rb = _rgb(a), _rgb(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * f) for x, y in zip(ra, rb))


def luminance(h: str) -> float:
    def canal(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------- Thème courant ----------
def definir_theme(nom: str) -> None:
    global _actuel
    _actuel = SOMBRE if nom == "sombre" else CLAIR


def charger_preference() -> str:
    """Thème choisi sur cet ordinateur (stocké localement, lisible avant la connexion)."""
    from PySide6.QtCore import QSettings
    return str(QSettings("StyleShop", "PortBouet").value("theme", "clair"))


def enregistrer_preference(nom: str) -> None:
    from PySide6.QtCore import QSettings
    QSettings("StyleShop", "PortBouet").setValue("theme", nom)


def jetons() -> dict:
    return _actuel


def generer_qss(t: dict | None = None) -> str:
    t = t or _actuel
    return f"""
* {{ font-family: "Nunito Sans", "Segoe UI", sans-serif; font-size: 15px; }}
QWidget {{ background: {t['fond']}; color: {t['texte']}; }}
QDialog {{ background: {t['carte']}; }}
QLabel {{ background: transparent; }}
QToolTip {{ background: {t['primaire']}; color: {t['texte_primaire']}; border: 1px solid {t['bordure']}; padding: 6px; border-radius: 6px; }}
QLabel[role="titre"] {{ font-family: "Rubik", "Segoe UI", sans-serif; font-size: 24px; font-weight: 600; }}
QLabel[role="section"] {{ font-family: "Rubik", "Segoe UI", sans-serif; font-size: 17px; font-weight: 600; }}
QLabel[role="aide"] {{ color: {t['texte2']}; font-size: 14px; }}
QLabel[role="erreur"] {{ color: {t['danger']}; font-size: 14px; }}
QLabel[role="alerte"] {{ color: {t['avertissement']}; font-size: 14px; }}
QLabel[role="succes"] {{ color: {t['succes']}; font-size: 14px; font-weight: 600; }}
QLabel[role="montant"] {{ font-size: 24px; font-weight: 700; }}
QLabel[role="total"] {{ font-family: "Rubik", "Segoe UI", sans-serif; font-size: 34px; font-weight: 700; }}
QLabel[role="badge"] {{ background: {t['survol']}; color: {t['accent_fort']}; border-radius: 14px; padding: 5px 14px; font-weight: 600; }}
QLineEdit, QComboBox, QSpinBox, QDateEdit {{ background: {t['carte']}; border: 1.5px solid {t['bordure']}; border-radius: {RAYON}px;
             padding: 8px 12px; min-height: 28px; selection-background-color: {t['accent']}; selection-color: {t['texte_accent']}; }}
QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDateEdit:hover {{ border-color: {t['texte2']}; }}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {{ border: 2px solid {t['accent_fort']}; padding: 7px 11px; }}
QLineEdit[invalide="true"], QComboBox[invalide="true"] {{ border: 2px solid {t['danger']}; padding: 7px 11px; }}
QSpinBox {{ font-weight: 700; font-size: 17px; }}
QComboBox QAbstractItemView {{ background: {t['carte']}; border: 1px solid {t['bordure']};
             selection-background-color: {t['accent']}; selection-color: {t['texte_accent']}; }}
QPushButton {{ background: {t['carte']}; border: 1.5px solid {t['bordure']}; border-radius: {RAYON}px;
               padding: 8px 18px; min-height: 28px; min-width: 44px; }}
QPushButton:hover {{ border-color: {t['accent_fort']}; }}
QPushButton:focus {{ border: 2px solid {t['accent_fort']}; }}
QPushButton[role="accent"] {{ background: {t['accent']}; color: {t['texte_accent']}; border: none; font-weight: 600; }}
QPushButton[role="danger"] {{ background: {t['danger']}; color: {t['texte_danger']}; border: none; font-weight: 600; }}
QPushButton[chip="true"] {{ padding: 6px 16px; min-height: 32px; }}
QPushButton[menu="true"] {{ padding: 12px 16px; min-height: 44px; border: none; }}
QPushButton:disabled {{ background: {t['bordure']}; color: {t['texte2']}; border: none; }}
QFrame#menu {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {t['menu_debut']}, stop:1 {t['menu_fin']}); }}
QFrame#menu QLabel {{ color: {t['texte_primaire']}; }}
QFrame#menu QLabel[role="aide"] {{ color: {t['menu_texte2']}; }}
QFrame#entete {{ background: {t['carte']}; border-bottom: 1px solid {t['bordure']}; }}
QFrame[carte="true"] {{ background: {t['carte']}; border: 1px solid {t['bordure']}; border-radius: {RAYON}px; }}
QFrame[carte="true"] QLabel {{ border: none; }}
QTableWidget {{ background: {t['carte']}; alternate-background-color: {t['fond']};
               border: 1px solid {t['bordure']}; border-radius: {RAYON}px; gridline-color: {t['bordure']}; }}
QTableWidget::item {{ padding: 0 8px; }}
QTableWidget::item:hover {{ background: {t['survol']}; }}
QTableWidget::item:selected {{ background: {t['accent']}; color: {t['texte_accent']}; }}
QHeaderView::section {{ background: {t['fond']}; color: {t['texte']}; padding: 10px 8px; border: 0;
               border-bottom: 2px solid {t['bordure']}; font-weight: 600; }}
QListWidget {{ background: {t['carte']}; border: 1px solid {t['bordure']}; border-radius: {RAYON}px; }}
QListWidget:focus {{ border: 2px solid {t['accent_fort']}; }}
QListWidget::item {{ border-bottom: 1px solid {t['bordure']}; }}
QListWidget::item:selected {{ background: {t['survol']}; }}
QTabWidget::pane {{ border: 1px solid {t['bordure']}; border-radius: {RAYON}px; background: {t['carte']}; top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 10px 20px; min-height: 24px; border-bottom: 3px solid transparent; }}
QTabBar::tab:hover {{ border-bottom: 3px solid {t['bordure']}; }}
QTabBar::tab:selected {{ font-weight: 600; border-bottom: 3px solid {t['accent_fort']}; }}
QTabBar::tab:focus {{ border: 2px solid {t['accent_fort']}; }}
QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t['bordure']}; border-radius: 5px; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background: {t['texte2']}; }}
QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {t['bordure']}; border-radius: 5px; min-width: 32px; }}
QScrollBar::handle:horizontal:hover {{ background: {t['texte2']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
"""
