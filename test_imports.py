try:
    from faker import Faker
    print("✅ Faker importado com sucesso!")
    print(f"Versão: {Faker.__version__}")
except ImportError as e:
    print(f"❌ Erro: {e}")

try:
    import pandas as pd
    print(f"✅ Pandas importado com sucesso! Versão: {pd.__version__}")
except ImportError as e:
    print(f"❌ Erro: {e}")

try:
    import openpyxl
    print(f"✅ Openpyxl importado com sucesso! Versão: {openpyxl.__version__}")
except ImportError as e:
    print(f"❌ Erro: {e}")

import sys
print(f"\n📍 Python executando de: {sys.executable}")
print(f"📍 Versão: {sys.version}")