#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_dremio_connection.py
=========================
Testa a conexão com o Dremio usando as variáveis de ambiente definidas
no arquivo .env da raiz do projeto.

Estratégia de autenticação (em ordem de prioridade):
  1. Personal Access Token (DREMIO_TOKEN)  — recomendado
  2. Usuário + Senha (DREMIO_USERNAME / DREMIO_PASSWORD)

Variáveis esperadas no .env:
    DREMIO_HOST      - URL base do Dremio (ex: https://dremio.empresa.com)
    DREMIO_TOKEN     - Personal Access Token (PAT)  ← preferencial
    DREMIO_USERNAME  - Usuário (alternativa ao PAT)
    DREMIO_PASSWORD  - Senha   (alternativa ao PAT)
    DREMIO_PORT      - Porta (opcional; padrão 443 para HTTPS, 9047 para HTTP)

Uso:
    python test_dremio_connection.py
"""

import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse, urlunparse

# --------------------------------------------------------------------------- #
# Carrega variáveis do .env
# --------------------------------------------------------------------------- #
try:
    from dotenv import load_dotenv
except ImportError:
    sys.exit(
        "ERRO: python-dotenv não instalado.\n"
        "Instale com:  pip install python-dotenv"
    )

try:
    import requests
    from requests.exceptions import ConnectionError, Timeout, HTTPError
except ImportError:
    sys.exit(
        "ERRO: requests não instalado.\n"
        "Instale com:  pip install requests"
    )

PROJECT_ROOT = Path(__file__).resolve().parent
env_path = PROJECT_ROOT / ".env"

if not env_path.exists():
    print(f"⚠️  Arquivo .env não encontrado em: {env_path}")
    print("   Crie o arquivo .env com base no .env.example e tente novamente.")
    sys.exit(1)

load_dotenv(env_path)
print(f"✅ Arquivo .env carregado: {env_path}")

# --------------------------------------------------------------------------- #
# Monta a URL base do Dremio
# --------------------------------------------------------------------------- #
raw_host = os.getenv("DREMIO_HOST", "").strip().rstrip("/")
if not raw_host:
    print("\n❌ Variável DREMIO_HOST não definida no .env.")
    sys.exit(1)

# Garante que há scheme
if not raw_host.startswith(("http://", "https://")):
    raw_host = "https://" + raw_host

# Sobrescreve porta se DREMIO_PORT informado
dremio_port = os.getenv("DREMIO_PORT", "").strip()
if dremio_port:
    parsed = urlparse(raw_host)
    raw_host = urlunparse(parsed._replace(netloc=f"{parsed.hostname}:{dremio_port}"))

BASE_URL = raw_host
print(f"\n📋 Host Dremio: {BASE_URL}")

# --------------------------------------------------------------------------- #
# Determina o token de autenticação
# --------------------------------------------------------------------------- #
pat_token = os.getenv("DREMIO_TOKEN", "").strip()
username = os.getenv("DREMIO_USERNAME", "").strip()
password = os.getenv("DREMIO_PASSWORD", "").strip()

auth_token = None
auth_method = None

if pat_token:
    auth_token = pat_token
    auth_method = "Personal Access Token (PAT)"
    print(f"🔑 Autenticação: {auth_method}")

elif username and password:
    print(f"🔑 Autenticação: Usuário/Senha (usuário: {username})")
    print(f"\n⏳ Autenticando via /apiv2/login ...")
    start = time.time()
    try:
        resp = requests.post(
            f"{BASE_URL}/apiv2/login",
            json={"userName": username, "password": password},
            headers={"Content-Type": "application/json"},
            timeout=15,
            verify=True,
        )
        resp.raise_for_status()
        auth_token = resp.json().get("token")
        elapsed = time.time() - start
        print(f"✅ Login bem-sucedido em {elapsed:.2f}s")
        auth_method = "Usuário/Senha"
    except HTTPError as exc:
        print(f"❌ Falha no login HTTP {exc.response.status_code}: {exc.response.text[:200]}")
        sys.exit(1)
    except (ConnectionError, Timeout) as exc:
        print(f"❌ Erro de rede ao autenticar: {exc}")
        sys.exit(1)

else:
    print("\n❌ Nenhuma credencial encontrada no .env.")
    print("   Defina DREMIO_TOKEN  OU  DREMIO_USERNAME + DREMIO_PASSWORD.")
    sys.exit(1)

if not auth_token:
    print("\n❌ Token de autenticação vazio após login.")
    sys.exit(1)

headers = {
    "Authorization": f"Bearer {auth_token}",
    "Content-Type": "application/json",
}

# --------------------------------------------------------------------------- #
# Helper: requisição GET com tratamento de erro unificado
# --------------------------------------------------------------------------- #
def get_json(path: str, label: str):
    try:
        r = requests.get(f"{BASE_URL}{path}", headers=headers, timeout=15, verify=True)
        r.raise_for_status()
        return r.json()
    except HTTPError as exc:
        print(f"   ⚠️  {label}: HTTP {exc.response.status_code} — {exc.response.text[:120]}")
    except Exception as exc:
        print(f"   ⚠️  {label}: {type(exc).__name__}: {exc}")
    return None

# --------------------------------------------------------------------------- #
# Testa a conexão com uma consulta SQL simples
# --------------------------------------------------------------------------- #
print(f"\n⏳ Testando conexão com query SQL ...")
start = time.time()

try:
    resp = requests.post(
        f"{BASE_URL}/api/v3/sql",
        headers=headers,
        json={"sql": "SELECT 1 AS ok, CURRENT_TIMESTAMP AS server_time"},
        timeout=30,
        verify=True,
    )
    resp.raise_for_status()
    elapsed = time.time() - start
    job_id = resp.json().get("id", "N/A")
    print(f"✅ Job SQL submetido em {elapsed:.2f}s  (job_id: {job_id})")

    # Aguarda conclusão do job (polling simples)
    max_wait, interval = 30, 2
    waited = 0
    job_state = "RUNNING"
    while job_state in ("RUNNING", "STARTING", "ENQUEUED") and waited < max_wait:
        time.sleep(interval)
        waited += interval
        job_data = get_json(f"/api/v3/job/{job_id}", "status do job")
        if job_data:
            job_state = job_data.get("jobState", "UNKNOWN")

    if job_state == "COMPLETED":
        results = get_json(f"/api/v3/job/{job_id}/results?offset=0&limit=1", "resultado SQL")
        if results and results.get("rows"):
            row = results["rows"][0]
            print(f"   Resultado SQL   : ok={row.get('ok')}, server_time={row.get('server_time')}")
    else:
        print(f"   ⚠️  Job finalizado com estado: {job_state}")

except HTTPError as exc:
    elapsed = time.time() - start
    print(f"❌ Falha na query SQL após {elapsed:.2f}s: HTTP {exc.response.status_code}")
    print(f"   {exc.response.text[:300]}")
    sys.exit(1)
except (ConnectionError, Timeout) as exc:
    elapsed = time.time() - start
    print(f"❌ Erro de rede após {elapsed:.2f}s: {exc}")
    sys.exit(1)

# --------------------------------------------------------------------------- #
# Informações do cluster / servidor
# --------------------------------------------------------------------------- #
print(f"\n🔍 Coletando informações do servidor ...")

# Info do usuário logado
user_info = get_json("/apiv2/me", "info do usuário")
if user_info:
    print(f"   Usuário         : {user_info.get('name', 'N/A')} ({user_info.get('email', 'N/A')})")
    print(f"   Perfil          : {user_info.get('admin', False) and 'Admin' or 'Usuário'}")

# Versão do Dremio via endpoint de informações do sistema
server_info = get_json("/apiv2/info", "info do servidor")
if server_info:
    print(f"   Versão Dremio   : {server_info.get('version', 'N/A')}")
    print(f"   Edição          : {server_info.get('edition', 'N/A')}")

# --------------------------------------------------------------------------- #
# Lista fontes de dados (catálogo raiz)
# --------------------------------------------------------------------------- #
print(f"\n📂 Listando fontes de dados (catálogo raiz) ...")
catalog = get_json("/api/v3/catalog", "catálogo")
if catalog:
    items = catalog.get("data", [])
    sources = [i for i in items if i.get("type") in ("SOURCE", "HOME", "SPACE")]
    if sources:
        print(f"   {'Nome':<35} {'Tipo'}")
        print(f"   {'-'*35} {'-'*15}")
        for s in sources[:20]:
            name = s.get("path", ["N/A"])
            name_str = name[0] if isinstance(name, list) else str(name)
            print(f"   {name_str:<35} {s.get('type', 'N/A')}")
        if len(sources) > 20:
            print(f"   ... (+{len(sources)-20} itens)")
    else:
        print("   Nenhuma fonte de dados encontrada (verifique permissões).")

# --------------------------------------------------------------------------- #
# Resultado final
# --------------------------------------------------------------------------- #
print(f"\n🎉 Teste de conexão Dremio concluído com sucesso!")
print(f"   Método de autenticação : {auth_method}")
print(f"   Host                   : {BASE_URL}")
