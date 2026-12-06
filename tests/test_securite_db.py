"""Sécurité côté MySQL : le compte vendeur ne peut jamais lire les prix d'achat (ignoré si MySQL indisponible)."""
import pytest
from database.connexion import ouvrir


def _vendeur():
    try:
        return ouvrir("vendeur")
    except Exception:
        pytest.skip("MySQL indisponible")


@pytest.mark.parametrize("requete", [
    "SELECT prix_achat_reel FROM articles",
    "SELECT prix_achat_reel FROM vue_articles_vendeur",
    "SELECT * FROM lignes_vente",
    "SELECT * FROM ventes",
    "SELECT * FROM utilisateurs",
    "UPDATE articles SET prix_vente = 0 WHERE id = -1",
    "DELETE FROM articles WHERE id = -1",
])
def test_vendeur_refuse(requete):
    conn = _vendeur()
    try:
        cur = conn.cursor()
        with pytest.raises(Exception):
            cur.execute(requete)
            cur.fetchall()
    finally:
        conn.close()


def test_vue_vendeur_sans_colonne_d_achat():
    conn = _vendeur()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM vue_articles_vendeur LIMIT 1")
        cur.fetchall()
        colonnes = [d[0] for d in cur.description]
        assert colonnes and not any("achat" in c for c in colonnes)
    finally:
        conn.close()
