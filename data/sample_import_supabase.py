#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
sample_import_supabase.py
=========================
Importa a amostra de Notas Fiscais Eletrônicas (CSV) para o banco PostgreSQL
do Supabase usando o método nativo de carga em massa COPY (... FROM STDIN).

- Lê as credenciais do arquivo .env (python-dotenv) na raiz do projeto.
- Deriva a lista de colunas diretamente do cabeçalho do CSV (robusto a mudanças).
- Usa COPY com FORMAT csv, que trata corretamente o JSON de `impostos_detalhados`
  (vírgulas/aspas internas) e os campos `observacoes` com quebras de linha.
- Reseta a sequência do SERIAL `id` após a carga (o CSV traz id explícito).

Pré-requisitos:
    pip install psycopg2-binary python-dotenv      # (ou: pip install "psycopg[binary]")

Uso:
    python data/sample_import_supabase.py                         # importa o [100].csv
    python data/sample_import_supabase.py --csv "data/sample/nfes_amostra_... [100000].csv"
    python data/sample_import_supabase.py --create --truncate     # cria a tabela e limpa antes
    python data/sample_import_supabase.py --schema public --table nfes_amostra
"""

import argparse
import csv
import io
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# --------------------------------------------------------------------------- #
# Caminhos e padrões (lidos do .env)
# --------------------------------------------------------------------------- #
PROJECT_ROOT = Path(__file__).resolve().parent.parent          # .../brazilian_tax_agent

# Carrega o .env cedo, para que DEFAULT_SCHEMA/DEFAULT_TABLE sirvam de default na CLI.
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_CSV = PROJECT_ROOT / "data" / "sample" / "nfes_amostra_20260607-050236 [100].csv"
DEFAULT_SCHEMA = os.getenv("DEFAULT_SCHEMA", "public")
DEFAULT_TABLE = os.getenv("DEFAULT_TABLE", "nfes_amostra")

# DDL de segurança (usado apenas com --create). Corrige o tipo ausente de
# `destinatario_inscricao_estadual` presente no sample_migration_postgresql.sql.
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table} (
    id                              SERIAL PRIMARY KEY,
    chave_acesso                    VARCHAR(44) NOT NULL,
    numero                          INTEGER NOT NULL,
    serie                           INTEGER NOT NULL,
    tipo                            VARCHAR(5),
    modelo                          INTEGER NOT NULL,
    emitente_cnpj                   VARCHAR(18) NOT NULL,
    emitente_razao_social           VARCHAR(200) NOT NULL,
    emitente_inscricao_estadual     VARCHAR(20),
    emitente_uf                     CHAR(2),
    emitente_regime_tributario      VARCHAR(30),
    destinatario_cnpj               VARCHAR(18),
    destinatario_razao_social       VARCHAR(200),
    destinatario_inscricao_estadual VARCHAR(20),
    destinatario_uf                 CHAR(2),
    valor_produtos                  NUMERIC(15,2) NOT NULL,
    valor_frete                     NUMERIC(15,2) DEFAULT 0,
    valor_desconto                  NUMERIC(15,2) DEFAULT 0,
    valor_total_nota                NUMERIC(15,2) NOT NULL,
    valor_total_impostos            NUMERIC(15,2) NOT NULL,
    impostos_detalhados             JSONB,
    cfop                            VARCHAR(4),
    cfop_descricao                  VARCHAR(200),
    natureza_operacao               VARCHAR(100),
    data_emissao                    TIMESTAMP NOT NULL,
    data_autorizacao                TIMESTAMP,
    status                          VARCHAR(15),
    consolidada                     BOOLEAN DEFAULT FALSE,
    data_consolidacao               DATE,
    observacoes                     TEXT,
    created_at                      TIMESTAMP DEFAULT NOW()
);
"""


# --------------------------------------------------------------------------- #
# Driver (psycopg2 preferencial; psycopg v3 como fallback)
# --------------------------------------------------------------------------- #
def get_driver():
    """Retorna ('psycopg2', módulo) ou ('psycopg', módulo); encerra se nenhum existir."""
    try:
        import psycopg2  # noqa
        return "psycopg2", psycopg2
    except ImportError:
        pass
    try:
        import psycopg  # noqa  (psycopg v3)
        return "psycopg", psycopg
    except ImportError:
        sys.exit(
            "ERRO: driver PostgreSQL não encontrado.\n"
            "Instale com:  pip install psycopg2-binary\n"
            '         ou:  pip install "psycopg[binary]"'
        )


# --------------------------------------------------------------------------- #
# Conexão a partir das variáveis do .env
# --------------------------------------------------------------------------- #
def build_conn_kwargs():
    """Monta os parâmetros de conexão a partir das variáveis SUPABASE_* do .env."""
    required = ["SUPABASE_HOST", "SUPABASE_PORT", "SUPABASE_DATABASE",
                "SUPABASE_USERNAME", "SUPABASE_PASSWORD"]
    missing = [v for v in required if not os.getenv(v)]
    if missing:
        sys.exit(f"ERRO: variáveis ausentes no .env: {', '.join(missing)}")

    return {
        "host": os.getenv("SUPABASE_HOST"),
        "port": os.getenv("SUPABASE_PORT"),
        "dbname": os.getenv("SUPABASE_DATABASE"),
        "user": os.getenv("SUPABASE_USERNAME"),
        "password": os.getenv("SUPABASE_PASSWORD"),
        "sslmode": "require",          # Supabase exige conexão TLS
    }


# --------------------------------------------------------------------------- #
# Leitura do cabeçalho do CSV -> lista de colunas
# --------------------------------------------------------------------------- #
def read_header(csv_path: Path):
    # utf-8-sig remove o BOM, se presente, do nome da 1ª coluna.
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        header = next(csv.reader(fh))
    return [c.strip() for c in header]


def quote_ident(name: str) -> str:
    """Escapa um identificador SQL com aspas duplas."""
    return '"' + name.replace('"', '""') + '"'


# --------------------------------------------------------------------------- #
# Importação via COPY
# --------------------------------------------------------------------------- #
def import_csv(csv_path: Path, schema: str, table: str, do_create: bool, do_truncate: bool):
    driver_name, driver = get_driver()
    columns = read_header(csv_path)
    col_list = ", ".join(quote_ident(c) for c in columns)

    # Alvo qualificado: "schema"."tabela"
    target = f"{quote_ident(schema)}.{quote_ident(table)}"

    copy_sql = (
        f"COPY {target} ({col_list}) "
        f"FROM STDIN WITH (FORMAT csv, HEADER true)"
    )

    print(f"Driver .............: {driver_name}")
    print(f"Arquivo ............: {csv_path.name}")
    print(f"Destino ............: {schema}.{table}")
    print(f"Colunas ({len(columns)}) ...: {col_list}\n")

    conn_kwargs = build_conn_kwargs()
    print(f"Conectando em {conn_kwargs['host']}:{conn_kwargs['port']}/"
          f"{conn_kwargs['dbname']} como {conn_kwargs['user']} ...")

    conn = driver.connect(**conn_kwargs)
    try:
        with conn.cursor() as cur:
            if do_create:
                print(f"» Garantindo schema '{schema}' (IF NOT EXISTS) ...")
                cur.execute(f"CREATE SCHEMA IF NOT EXISTS {quote_ident(schema)};")
                print("» Criando tabela (IF NOT EXISTS) ...")
                cur.execute(CREATE_TABLE_SQL.format(table=target))

            if do_truncate:
                print("» Limpando tabela (TRUNCATE) ...")
                cur.execute(f"TRUNCATE TABLE {target} RESTART IDENTITY;")

            print("» Executando COPY ...")
            # utf-8-sig garante que o BOM não vá no fluxo enviado ao Postgres.
            with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
                if driver_name == "psycopg2":
                    # psycopg2: copy_expert lê de um file-like
                    cur.copy_expert(copy_sql, fh)
                else:
                    # psycopg v3: context manager de cópia
                    with cur.copy(copy_sql) as cp:
                        while True:
                            chunk = fh.read(65536)
                            if not chunk:
                                break
                            cp.write(chunk)

            # Total de linhas na tabela após a carga
            cur.execute(f"SELECT COUNT(*) FROM {target};")
            total = cur.fetchone()[0]

            # Reseta a sequência do SERIAL id (CSV traz id explícito)
            if "id" in columns:
                print("» Ajustando a sequência do id (setval) ...")
                cur.execute(
                    "SELECT setval("
                    "  pg_get_serial_sequence(%s, 'id'),"
                    f"  COALESCE((SELECT MAX(id) FROM {target}), 1),"
                    "  true)",
                    (target,),
                )

        conn.commit()
        print(f"\n✓ Importação concluída. Linhas em '{schema}.{table}': {total}")
    except Exception as exc:
        conn.rollback()
        print(f"\n✗ Falha na importação — rollback aplicado.\n{type(exc).__name__}: {exc}")
        raise
    finally:
        conn.close()


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main():
    parser = argparse.ArgumentParser(
        description="Importa NF-e (CSV) para o Supabase/PostgreSQL via COPY."
    )
    parser.add_argument("--csv", default=str(DEFAULT_CSV),
                        help="Caminho do arquivo CSV (padrão: amostra [100]).")
    parser.add_argument("--schema", default=DEFAULT_SCHEMA,
                        help=f"Schema destino (padrão do .env: {DEFAULT_SCHEMA}).")
    parser.add_argument("--table", default=DEFAULT_TABLE,
                        help=f"Tabela destino (padrão do .env: {DEFAULT_TABLE}).")
    parser.add_argument("--create", action="store_true",
                        help="Cria a tabela (CREATE TABLE IF NOT EXISTS) antes da carga.")
    parser.add_argument("--truncate", action="store_true",
                        help="Limpa a tabela (TRUNCATE) antes da carga.")
    args = parser.parse_args()

    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    csv_path = Path(args.csv)
    if not csv_path.is_absolute():
        csv_path = (PROJECT_ROOT / csv_path).resolve()
    if not csv_path.exists():
        sys.exit(f"ERRO: CSV não encontrado: {csv_path}")

    import_csv(csv_path, args.schema, args.table, args.create, args.truncate)


if __name__ == "__main__":
    main()
