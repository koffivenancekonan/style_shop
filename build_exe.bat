@echo off
REM Cree l'executable dans dist\StyleShop (a lancer depuis la racine du projet)
call venv\Scripts\activate
pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name StyleShop --add-data "assets;assets" --collect-submodules mysql.connector main.py
if errorlevel 1 (
  echo.
  echo ECHEC de la creation de l'executable. Copiez le message ci-dessus.
  pause
  exit /b 1
)
copy .env.example dist\StyleShop\.env.example
copy .env.vendeur.example dist\StyleShop\.env.vendeur.example
xcopy /E /I /Y database dist\StyleShop\database
copy sauvegarde.bat dist\StyleShop\sauvegarde.bat
echo.
echo Termine. Dossier a copier sur l'ordinateur de la boutique : dist\StyleShop
echo Il faut y creer un fichier .env (voir README.md) avant de lancer StyleShop.exe
pause
