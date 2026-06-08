#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_supabase_connection.py
===========================
Testa a conexão com o banco de dados Supabase/PostgreSQL usando as
variáveis de ambiente definidas no arquivo .env da raiz do projeto.

Variáveis esperadas no .env:
    SUPABASE_HOST      - Host do banco (ex: db.xxxx.supabase.co)
    SUPABASE_PORT      - Porta (normalmente 5432 ou 6543 para pooler)
    SUPABASE_DATABASE  - Nome do banco (normalmente "postgres")
    SUPABASE_USERNAME  - Usuário (normalmente "postgres")
    SUPABASE_PASSWORD  - Senha do banco

Uso:
    python test_supabase_connection.py
"""

import os
import sys
import time
from pathlib import Path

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

PROJECT_ROOT = Path(__file__).resolve().parent
env_path = PROJECT_ROOT / ".env"

if not env_path.exists():
    print(f"⚠️  Arquivo .env não encontrado em: {env_path}")
    print("   Crie o arquivo .env com base no .env.example e tente novamente.")
    sys.exit(1)

load_dotenv(env_path)
print(f"✅ Arquivo .env carregado: {env_path}")

# --------------------------------------------------------------------------- #
# Valida variáveis obrigatórias
# --------------------------------------------------------------------------- #
REQUIRED_VARS = [
    "SUPABASE_HOST",
    "SUPABASE_PORT",
    "SUPABASE_DATABASE",
    "SUPABASE_USERNAME",
    "SUPABASE_PASSWORD",
]

missing = [v for v in REQUIRED_VARS if not os.getenv(v)]
if missing:
    print(f"\n❌ Variáveis ausentes no .env: {', '.join(missing)}")
    print("   Consulte o arquivo .env.example para referência.")
    sys.exit(1)

conn_params = {
    "host":     os.getenv("SUPABASE_HOST"),
    "port":     os.getenv("SUPABASE_PORT"),
    "dbname":   os.getenv("SUPABASE_DATABASE"),
    "user":     os.getenv("SUPABASE_USERNAME"),
    "password": os.getenv("SUPABASE_PASSWORD"),
    "sslmode":  "require",
    "connect_timeout": 10,
}

print("\n📋 Parâmetros de conexão:")
print(f"   Host     : {conn_params['host']}")
print(f"   Porta    : {conn_params['port']}")
print(f"   Banco    : {conn_params['dbname']}")
print(f"   Usuário  : {conn_params['user']}")
print(f"   Senha    : {'*' * len(conn_params['password'])}")
print(f"   SSL      : {conn_params['sslmode']}")

# --------------------------------------------------------------------------- #
# Importa driver PostgreSQL (psycopg2 ou psycopg v3)
# --------------------------------------------------------------------------- #
driver_name = None
driver = None

try:
    import psycopg2
    driver_name, driver = "psycopg2", psycopg2
except ImportError:
    pass

if driver is None:
    try:
        import psycopg
        driver_name, driver = "psycopg", psycopg
    except ImportError:
        pass

if driver is None:
    sys.exit(
        "\n❌ Driver PostgreSQL não encontrado.\n"
        "   Instale com:  pip install psycopg2-binary\n"
        '            ou:  pip install "psycopg[binary]"'
    )

print(f"\n🔌 Driver PostgreSQL: {driver_name}")

# --------------------------------------------------------------------------- #
# Testa a conexão
# --------------------------------------------------------------------------- #
print(f"\n⏳ Conectando em {conn_params['host']}:{conn_params['port']}/{conn_params['dbname']} ...")
start = time.time()

try:
    conn = driver.connect(**conn_params)
    elapsed = time.time() - start
    print(f"✅ Conexão estabelecida em {elapsed:.2f}s")

    with conn.cursor() as cur:
        # Versão do PostgreSQL
        cur.execute("SELECT version();")
        pg_version = cur.fetchone()[0]
        print(f"\n📊 Versão do servidor: {pg_version}")

        # Banco e usuário atuais
        cur.execute("SELECT current_database(), current_user, NOW() AT TIME ZONE 'UTC';")
        db, user, server_time = cur.fetchone()
        print(f"   Banco atual   : {db}")
        print(f"   Usuário atual : {user}")
        print(f"   Hora servidor : {server_time} UTC")

        # Lista os schemas visíveis
        cur.execute(
            "SELECT schema_name FROM information_schema.schemata "
            "WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast') "
            "ORDER BY schema_name;"
        )
        schemas = [row[0] for row in cur.fetchall()]
        print(f"\n📂 Schemas disponíveis: {', '.join(schemas)}")

        # Lista as tabelas no schema público
        cur.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public' AND table_type = 'BASE TABLE' "
            "ORDER BY table_name;"
        )
        tables = [row[0] for row in cur.fetchall()]
        if tables:
            print(f"📋 Tabelas em 'public': {', '.join(tables)}")
        else:
            print("📋 Nenhuma tabela encontrada no schema 'public'.")

    conn.close()
    print(f"\n🎉 Teste de conexão concluído com sucesso!")

except Exception as exc:
    elapsed = time.time() - start
    print(f"\n❌ Falha na conexão após {elapsed:.2f}s")
    print(f"   Tipo  : {type(exc).__name__}")
    print(f"   Detalhe: {exc}")
    print("\n💡 Verifique:")
    print("   - As variáveis SUPABASE_* no arquivo .env")
    print("   - Se o projeto Supabase está ativo (não pausado)")
    print("   - Se o IP de origem tem acesso permitido nas regras do Supabase")
    sys.exit(1)
