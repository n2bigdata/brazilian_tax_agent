# Dados — `brazilian_tax_agent`

Conjunto de dados de **Notas Fiscais Eletrônicas (NF-e) brasileiras** usado para demonstração de
RAG e Ledger fiscal. Esta pasta contém a base de amostra, as migrações de schema em vários
dialetos SQL e os scripts de importação/auditoria.

---

## 1. Contexto dos dados

| Atributo | Valor |
|---|---|
| Descrição | Base de Notas Fiscais Eletrônicas Brasileiras |
| Tabela canônica | `public.nfes_amostra` |
| Regimes tributários | Simples Nacional · Lucro Real · Lucro Presumido |
| Status possíveis | Autorizada · Cancelada · Denegada · Rejeitada · Consolidada · Pendente |
| Tipos de documento | NFe · NFCe · NFSe |
| Moeda | BRL (`DECIMAL(15,2)`) |
| Impostos | `ICMS, IPI, PIS, COFINS, IRPJ, CSLL, ISS, SIMPLES_NACIONAL` (em JSON) |

**Observações sobre a amostra atual** (apuradas em auditoria — ver `sample/audit_fiscal.py`):

- A integridade aritmética é sólida: `valor_total_nota = valor_produtos + valor_frete − valor_desconto`
  e `Σ impostos_detalhados = valor_total_impostos` batem em 100% dos registros.
- A **base de cálculo** de todos os impostos da amostra é `valor_total_nota`.
- As **datas de emissão** concentram-se em **2025** (o dicionário `nfes_schema.json` ainda
  declara período `2022–2024` e `total_registros: 500` — divergência conhecida).
- Há inconsistências fiscais propositais para fins de demonstração (ex.: tributo destacado em
  notas Canceladas/Rejeitadas/Denegadas, CFOP × UF incoerentes, ISS em documento de mercadoria).

---

## 2. Estrutura da tabela `nfes_amostra`

> Tabela principal de armazenamento das Notas Fiscais Eletrônicas.
> Tipos abaixo referenciam o PostgreSQL (`sample_migration_postgresql.sql`); comprimentos de
> `VARCHAR` e comentários provêm de `sample_migration_mysql.sql`.

| # | Coluna | Tipo | Nulo | Descrição |
|---|---|---|:--:|---|
| 1 | `id` | `BIGINT` (identity, PK) | não | Identificador único da nota fiscal |
| 2 | `chave_acesso` | `VARCHAR(44)` | não | Chave de acesso NFe com 44 dígitos |
| 3 | `numero` | `BIGINT` | não | Número sequencial da nota fiscal |
| 4 | `serie` | `SMALLINT` | não | Série da nota fiscal (001 a 999) |
| 5 | `tipo` | `VARCHAR(5)` | sim | Tipo do documento fiscal (NFe, NFCe, NFSe) |
| 6 | `modelo` | `INTEGER` | não | Número do modelo da nota fiscal |
| 7 | `emitente_cnpj` | `VARCHAR(18)` | não | CNPJ do emitente no formato XX.XXX.XXX/XXXX-XX |
| 8 | `emitente_razao_social` | `VARCHAR(200)` | não | Razão social do emitente |
| 9 | `emitente_inscricao_estadual` | `VARCHAR(20)` | sim | Inscrição estadual do emitente |
| 10 | `emitente_uf` | `CHAR(2)` | sim | UF do emitente (ex: SP, RJ, MG) |
| 11 | `emitente_regime_tributario` | `VARCHAR(30)` | sim | Regime tributário do emitente (Simples Nacional, Lucro Real, Lucro Presumido) |
| 12 | `destinatario_cnpj` | `VARCHAR(18)` | sim | CNPJ do destinatário no formato XX.XXX.XXX/XXXX-XX |
| 13 | `destinatario_razao_social` | `VARCHAR(200)` | sim | Razão social do destinatário |
| 14 | `destinatario_inscricao_estadual` | `VARCHAR(20)` | sim | Inscrição estadual do destinatário |
| 15 | `destinatario_uf` | `CHAR(2)` | sim | UF do destinatário (ex: SP, RJ, MG) |
| 16 | `valor_produtos` | `NUMERIC(15,2)` | não | Valor total dos produtos sem impostos |
| 17 | `valor_frete` | `NUMERIC(15,2)` | sim | Valor do frete cobrado na operação (default 0) |
| 18 | `valor_desconto` | `NUMERIC(15,2)` | sim | Valor total de descontos aplicados (default 0) |
| 19 | `valor_total_nota` | `NUMERIC(15,2)` | não | Valor total da nota (produtos + frete − desconto) |
| 20 | `valor_total_impostos` | `NUMERIC(15,2)` | não | Soma de todos os impostos incidentes |
| 21 | `impostos_detalhados` | `JSONB` | sim | JSON com detalhamento de cada imposto: tipo, alíquota e valor |
| 22 | `cfop` | `VARCHAR(4)` | sim | Código Fiscal de Operações e Prestações |
| 23 | `cfop_descricao` | `VARCHAR(200)` | sim | Descrição do CFOP utilizado |
| 24 | `natureza_operacao` | `VARCHAR(100)` | sim | Descrição da natureza da operação (ex: Venda de mercadoria) |
| 25 | `data_emissao` | `TIMESTAMP` | não | Data e hora de emissão da nota fiscal |
| 26 | `data_autorizacao` | `TIMESTAMP` | sim | Data e hora de autorização pela SEFAZ |
| 27 | `status` | `VARCHAR(15)` | sim | Status atual da nota fiscal na SEFAZ (Autorizada, Cancelada, Denegada, Rejeitada, Consolidada, Pendente) |
| 28 | `consolidada` | `BOOLEAN` | sim | Indica se a nota foi consolidada contabilmente (default FALSE) |
| 29 | `data_consolidacao` | `DATE` | sim | Data em que a nota foi consolidada |
| 30 | `observacoes` | `TEXT` | sim | Informações complementares da nota fiscal |
| 31 | `created_at` | `TIMESTAMP` | sim | Data de inclusão do registro na base (default NOW()) |

### Exemplo de `impostos_detalhados`

```json
{
  "ICMS":   { "aliquota": 13.9, "valor": 9078.92 },
  "IRPJ":   { "aliquota": 15.0, "valor": 9797.40 },
  "CSLL":   { "aliquota": 9.0,  "valor": 5878.44 },
  "IPI":    { "aliquota": 0.95, "valor": 620.50 }
}
```

---

## 3. Arquivos de migração (schema)

| Arquivo | Dialeto | Papel |
|---|---|---|
| `sample_migration_postgresql.sql` | PostgreSQL | **Referência canônica** da estrutura (`public.nfes_amostra`) |
| `sample_migration_mysql.sql` | MySQL | **Fonte das descrições** das colunas (comentários inline) |
| `sample_migration_sqlserver.sql` | SQL Server | Estrutura espelhada + `extended properties` |
| `sample_migration.sql` | MySQL (genérico) | Modelo **normalizado** alternativo (`nfes_amostra` + `empresas` + `impostos_nfe`) |

Aplicar uma migração (exemplo PostgreSQL/Supabase):

```bash
psql "$SUPABASE_CONN" -f data/sample_migration_postgresql.sql
```

---

## 4. Arquivos de dados (`data/sample/`)

Cada amostra existe em vários formatos (`.csv`, `.json`, `.jsonl`, `.xlsx`); o número entre
colchetes indica a **quantidade de registros**:

| Amostra | Registros | Formatos |
|---|--:|---|
| `nfes_amostra_20260607-045116 [10]` | 10 | csv · json · jsonl · xlsx |
| `nfes_amostra_20260607-050236 [100]` | 100 | csv · json · jsonl · xlsx |
| `nfes_amostra_20260607-045444 [100000]` | 100.000 | csv · json · jsonl · xlsx |

> ⚠️ A contagem bruta de linhas dos CSV é maior que o nº de registros porque o campo
> `observacoes` contém quebras de linha dentro de aspas. Use um parser CSV (não `wc -l`).
> As variantes `(ajuste ids)` reindexam a coluna `id` sequencialmente.

Apoio: `nfes_schema.json` (dicionário), `audit_fiscal.py` + `achados_detalhe.txt` (auditoria fiscal).

---

## 5. Scripts gerados

### 5.1 `sample_import_supabase.py` — importação via `COPY`

Carga em massa para o Supabase/PostgreSQL usando o `COPY ... FROM STDIN` (driver `psycopg2`,
com fallback para `psycopg` v3). Lê credenciais e destino do `.env`.

```bash
pip install psycopg2-binary python-dotenv

# Importa o [100].csv para public.nfes_amostra (defaults do .env)
python data/sample_import_supabase.py

# Cria a tabela (IF NOT EXISTS) e limpa (TRUNCATE) antes de carregar
python data/sample_import_supabase.py --create --truncate

# Outro arquivo de origem
python data/sample_import_supabase.py --csv "data/sample/nfes_amostra_20260607-045444 [100000].csv"

# Sobrescrever schema/tabela de destino
python data/sample_import_supabase.py --schema staging --table nfes_2025
```

Argumentos: `--csv` · `--schema` (default `$DEFAULT_SCHEMA`) · `--table` (default `$DEFAULT_TABLE`) · `--create` · `--truncate`.

### 5.2 `sample_import_supabase.ps1` — importação via `psql \copy`

Script PowerShell que carrega o `.env`, monta a string de conexão a partir das variáveis
`$env:SUPABASE_*` e dispara o `\copy` do cliente `psql` (requer `psql` no `PATH`).

```powershell
# Importa o [100].csv para public.nfes_amostra (defaults do .env)
.\data\sample_import_supabase.ps1

# Outro arquivo de origem
.\data\sample_import_supabase.ps1 -CsvPath "data\sample\nfes_amostra_20260607-045444 [100000].csv"

# Sobrescrever schema/tabela de destino
.\data\sample_import_supabase.ps1 -Schema staging -Table nfes_2025
```

Parâmetros: `-CsvPath` · `-Schema` · `-Table` · `-EnvFile`.

### 5.3 `sample/audit_fiscal.py` — auditoria fiscal

Validador reexecutável (19 regras: integridade aritmética, regime × tributo, tipo × documento,
CFOP × UF, status × imposto). Gera `sample/achados_detalhe.txt`.

```bash
python data/sample/audit_fiscal.py
```

### 5.4 Outros utilitários presentes

| Script | Função |
|---|---|
| `sample_generation.py` | Geração sintética das amostras de NF-e |
| `sample_validation.py` | Validação rápida da amostra |
| `convert_json_2_jsonl.py` | Converte `.json` → `.jsonl` |

---

## 6. Variáveis de ambiente (`.env`)

Usadas pelos scripts de importação:

| Variável | Uso |
|---|---|
| `SUPABASE_HOST` / `SUPABASE_PORT` | Host e porta do Postgres |
| `SUPABASE_DATABASE` | Nome do banco (`postgres`) |
| `SUPABASE_USERNAME` / `SUPABASE_PASSWORD` | Credenciais |
| `DEFAULT_SCHEMA` | Schema de destino padrão (`public`) |
| `DEFAULT_TABLE` | Tabela de destino padrão (`nfes_amostra`) |

A conexão usa `sslmode=require` (exigido pelo Supabase).
