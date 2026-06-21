cd C:\Users\NOME_DO_PC\Desktop\estocadao_api_estoque_logo_verde

python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\activate
python -m pip install --upgrade -r requirements.txt
python run.py

python -m venv .venv