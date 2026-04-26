@echo off
echo ============================================
echo  E-Commerce Analytics - Pipeline ETL
echo ============================================
echo.
echo [1/2] Ingestion des donnees...
python pipeline\generate_data.py
echo.
echo [2/2] Lancement du serveur web...
echo Dashboard disponible sur http://127.0.0.1:8000
echo.
uvicorn app.main:app --reload
pause
