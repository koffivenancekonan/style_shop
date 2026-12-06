@echo off
REM Sauvegarde de la base style_shop_db dans le dossier "sauvegardes" (MySQL doit etre demarre)
set MYSQLDUMP=C:\xampp\mysql\bin\mysqldump.exe
if not exist "%MYSQLDUMP%" (
  echo mysqldump introuvable : %MYSQLDUMP%
  echo Modifiez la ligne MYSQLDUMP de ce fichier si XAMPP est installe ailleurs.
  pause
  exit /b 1
)
if not exist sauvegardes mkdir sauvegardes
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm"') do set HORODATAGE=%%i
echo Saisissez le mot de passe MySQL de style_admin :
"%MYSQLDUMP%" -u style_admin -p --routines style_shop_db > sauvegardes\style_shop_%HORODATAGE%.sql
if errorlevel 1 (
  echo ECHEC de la sauvegarde.
) else (
  echo Sauvegarde creee : sauvegardes\style_shop_%HORODATAGE%.sql
)
pause
