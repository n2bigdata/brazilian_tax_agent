# PowerShell - Execute linha por linha
cd C:\Dropbox\UP\PROJECTs\_active\dev\n2bigdata\brazilian_tax_agent
# py -3.12 -m venv venv
py -m venv venv
.\venv\Scripts\Activate.ps1
py --version
py -m pip install --upgrade pip
# pip install faker pandas openpyxl
pip install -r requirements.txt

# py data\sample_generation.py
py test_imports.py