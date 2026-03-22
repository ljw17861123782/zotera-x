@echo off
chcp 65001 >nul
echo ========================================
echo Starting Zotero Translation Backend...
echo ========================================
cd /d "D:\Software1\代码文件\zotera-x"
.\venv\Scripts\python.exe .\backend\server.py
pause
