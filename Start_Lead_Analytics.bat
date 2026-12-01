
@echo off
cd /d "C:\Users\lenovo\Desktop\Data_Analytics_App"

call .venv\Scripts\activate.bat

start "" http://localhost:8501

python -m streamlit run app.py --server.port 8501

pause
