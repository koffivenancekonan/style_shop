"""Accessibilité du thème : contraste minimum 4,5:1 pour tout texte, dans les deux thèmes."""
import pytest
from ui.theme import CLAIR, SOMBRE, contraste, melanger

PAIRES = [("texte", "fond"), ("texte", "carte"), ("texte2", "carte"), ("texte2", "fond"), ("texte", "survol"),
          ("texte_accent", "accent"), ("texte_accent", "accent2"), ("danger", "carte"), ("texte_danger", "danger"),
          ("succes", "carte"), ("texte_succes", "succes"), ("avertissement", "carte"),
          ("stock_faible_texte", "stock_faible_fond"), ("texte_primaire", "primaire"), ("texte_primaire", "menu_fin"),
          ("menu_texte2", "primaire"), ("menu_texte2", "menu_fin"), ("accent_fort", "carte"), ("accent_fort", "fond"),
          ("accent_fort", "survol")]


@pytest.mark.parametrize("theme", [CLAIR, SOMBRE])
def test_contraste_minimum(theme):
    for a, b in PAIRES:
        assert contraste(theme[a], theme[b]) >= 4.5, f"{a} sur {b}"


def test_les_deux_themes_ont_les_memes_jetons():
    assert set(CLAIR) == set(SOMBRE)


def test_melanger():
    assert melanger("#000000", "#FFFFFF", 0.0) == "#000000"
    assert melanger("#000000", "#FFFFFF", 1.0) == "#FFFFFF"
