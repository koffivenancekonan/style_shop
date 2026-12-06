# STYLE SHOP PORT-BOUËT : gestion de stock et de vente

Application de bureau (Python, PySide6, MySQL/XAMPP). Montants en FCFA, interface en français.

## 1. Installation pour le développement (VS Code)
1. Installer **Python 3.11+** (cocher « Add Python to PATH ») et **XAMPP** (seul MySQL est nécessaire).
2. Dans le dossier du projet : `python -m venv venv`, puis `venv\Scripts\activate`, puis `pip install -r requirements.txt`.
3. Copier `.env.example` en `.env` et y mettre les mots de passe MySQL.
4. XAMPP : démarrer **MySQL**. Dans phpMyAdmin > **Importer** : `database/schema.sql`, puis (démo) `database/donnees_demo.sql`.
   Pour une base déjà créée avant l'étape 3 : importer `database/maj_etape3.sql`.
5. `python main.py`. Au premier lancement, le mot de passe temporaire du compte `admin` s'affiche une seule fois.
   Comptes de démo (facultatif) : `python scripts/creer_comptes_demo.py`.
   Mot de passe admin perdu : `python scripts/reinitialiser_admin.py`.

## 2. Tests
`python -m pytest tests -v`. Les tests qui ont besoin de MySQL ou de PySide6 sont ignorés s'ils sont indisponibles.
Couverts : décrémentation du stock, calcul du bénéfice, valeur du stock, blocage du gestionnaire sur les données
d'achat (code et MySQL), validation des formulaires, reçu PDF sans prix d'achat, ouverture de tous les écrans.

## 3. Créer l'exécutable (.exe)
1. (Facultatif) Copier les polices .ttf dans `assets/fonts` (voir `assets/fonts/LISEZMOI.txt`).
2. Double-cliquer sur `build_exe.bat` (ou l'exécuter dans le terminal). Résultat : dossier `dist\StyleShop`.
3. Dans `dist\StyleShop`, créer le fichier `.env` (à côté de `StyleShop.exe`) à partir de `.env.example`.
4. Lancer `StyleShop.exe`.

## 4. Déploiement à la boutique
- Installer XAMPP sur l'ordinateur qui héberge la base. Dans le panneau XAMPP, cocher **Svc** à côté de MySQL pour qu'il
  démarre avec Windows, puis démarrer MySQL. Importer `schema.sql` (et changer les mots de passe MySQL avant).
- **Poste du propriétaire** : copier `dist\StyleShop` et créer un `.env` complet (admin + vendeur).
- **Poste de vente (gestionnaire)** : copier `dist\StyleShop` et créer un `.env` à partir de `.env.vendeur.example` (il ne
  contient **aucun** identifiant administrateur). Sur ce poste, un compte administrateur ne peut pas se connecter.
  Si le poste de vente est un autre ordinateur que celui de MySQL, mettre l'adresse de ce dernier dans `DB_HOST` et
  autoriser le compte `style_vendeur` depuis cette adresse (créer `'style_vendeur'@'adresse'` avec les mêmes droits).
- Le `.env` du propriétaire contient le mot de passe administrateur de MySQL : ne le laissez pas sur un poste
  accessible aux vendeurs.

## 5. Sauvegarde et restauration
- Lancer `sauvegarde.bat` (MySQL démarré) : crée un fichier daté dans `sauvegardes`. À faire régulièrement et à copier
  sur une clé USB ou un autre ordinateur.
- Restauration : phpMyAdmin > **Importer** > choisir le fichier de sauvegarde.

## 6. Raccourcis de la caisse
Entrée : ajouter l'article sélectionné · Suppr : retirer une ligne · Ctrl+Entrée : valider la vente · Échap : vider le panier.
