<#
.SYNOPSIS
    Importa a amostra de NF-e (CSV) para o Supabase/PostgreSQL usando psql + \copy.

.DESCRIPTION
    Script enxuto: carrega as variáveis do .env, monta a string de conexão a partir
    das variáveis $env:SUPABASE_* e dispara o comando \copy do psql (carga client-side).
    NÃO valida colunas nem dados — delega tudo ao psql/PostgreSQL.

    O \copy com "HEADER true" descarta a primeira linha (cabeçalho), o que também
    elimina o BOM UTF-8 presente no início do arquivo.

.PARAMETER CsvPath
    Caminho do CSV a importar. Padrão: amostra [100].

.PARAMETER Schema
    Schema de destino. Padrão: $env:DEFAULT_SCHEMA (do .env) ou 'public'.

.PARAMETER Table
    Tabela de destino. Padrão: $env:DEFAULT_TABLE (do .env) ou 'nfes_amostra'.

.PARAMETER EnvFile
    Caminho do arquivo .env. Padrão: raiz do projeto (pasta acima de \data).

.EXAMPLE
    .\data\sample_import_supabase.ps1
    .\data\sample_import_supabase.ps1 -CsvPath "data\sample\nfes_amostra_... [100000].csv"
#>

[CmdletBinding()]
param(
    [string]$CsvPath = (Join-Path $PSScriptRoot "sample\nfes_amostra_20260607-050236 [100].csv"),
    # Schema/Tabela: se não informados, caem para $env:DEFAULT_SCHEMA / $env:DEFAULT_TABLE
    # (carregados do .env logo abaixo); por fim, para 'public' / 'nfes_amostra'.
    [string]$Schema  = $null,
    [string]$Table   = $null,
    [string]$EnvFile = (Join-Path (Split-Path $PSScriptRoot -Parent) ".env")
)

$ErrorActionPreference = "Stop"

# --------------------------------------------------------------------------- #
# 1) Carrega o .env para as variáveis de ambiente ($env:)
# --------------------------------------------------------------------------- #
function Import-DotEnv {
    param([Parameter(Mandatory)][string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Arquivo .env não encontrado: $Path"
    }
    foreach ($raw in Get-Content -LiteralPath $Path -Encoding UTF8) {
        $line = $raw.Trim()
        if ($line -eq "" -or $line.StartsWith("#")) { continue }

        $idx = $line.IndexOf("=")
        if ($idx -lt 1) { continue }                       # ignora linhas sem '='

        $key = $line.Substring(0, $idx).Trim()
        $val = $line.Substring($idx + 1).Trim()

        # remove aspas externas, se houver
        if ($val.Length -ge 2 -and
            (($val.StartsWith('"') -and $val.EndsWith('"')) -or
             ($val.StartsWith("'") -and $val.EndsWith("'")))) {
            $val = $val.Substring(1, $val.Length - 2)
        }
        Set-Item -Path "Env:$key" -Value $val
    }
}

Write-Host "» Carregando variáveis de $EnvFile ..."
Import-DotEnv -Path $EnvFile

# Resolve schema/tabela: parâmetro > variável do .env > valor padrão
if ([string]::IsNullOrWhiteSpace($Schema)) {
    $Schema = if ($env:DEFAULT_SCHEMA) { $env:DEFAULT_SCHEMA } else { "public" }
}
if ([string]::IsNullOrWhiteSpace($Table)) {
    $Table = if ($env:DEFAULT_TABLE) { $env:DEFAULT_TABLE } else { "nfes_amostra" }
}

# --------------------------------------------------------------------------- #
# 2) Monta a string de conexão a partir das variáveis $env
# --------------------------------------------------------------------------- #
$required = @("SUPABASE_USERNAME","SUPABASE_PASSWORD","SUPABASE_HOST","SUPABASE_PORT","SUPABASE_DATABASE")
$missing  = $required | Where-Object { -not (Get-Item -Path "Env:$_" -ErrorAction SilentlyContinue) }
if ($missing) {
    throw "Variáveis ausentes no .env: $($missing -join ', ')"
}

# String de conexão (URI libpq). Obs.: se a senha tiver caracteres reservados de
# URI (@ : / ? #), faça o URL-encode ou use $env:PGPASSWORD em vez de embuti-la.
$ConnectionString = "postgresql://$($env:SUPABASE_USERNAME):$($env:SUPABASE_PASSWORD)@$($env:SUPABASE_HOST):$($env:SUPABASE_PORT)/$($env:SUPABASE_DATABASE)?sslmode=require"

# Garante codificação UTF-8 no cliente psql
$env:PGCLIENTENCODING = "UTF8"

Write-Host ("» Conexão: postgresql://{0}:*****@{1}:{2}/{3}?sslmode=require" -f `
    $env:SUPABASE_USERNAME, $env:SUPABASE_HOST, $env:SUPABASE_PORT, $env:SUPABASE_DATABASE)

# --------------------------------------------------------------------------- #
# 3) Verificações de ambiente
# --------------------------------------------------------------------------- #
if (-not (Get-Command psql -ErrorAction SilentlyContinue)) {
    throw "psql não encontrado no PATH. Instale o cliente PostgreSQL (psql)."
}
if (-not (Test-Path -LiteralPath $CsvPath)) {     # -LiteralPath: o [100] é curinga
    throw "CSV não encontrado: $CsvPath"
}
$CsvFull = (Resolve-Path -LiteralPath $CsvPath).Path

# --------------------------------------------------------------------------- #
# 4) Executa o \copy via psql
# --------------------------------------------------------------------------- #
# Alvo qualificado schema.tabela (a partir das variáveis do .env)
$Target = "$Schema.$Table"

# Sem lista de colunas: assume que a tabela corresponde ao CSV.
$copyCmd = "\copy $Target FROM '$CsvFull' WITH (FORMAT csv, HEADER true)"

# Se a tabela tiver colunas extras (ex.: created_at com DEFAULT), use a forma
# abaixo com a lista de colunas do CSV (descomente e ajuste):
# $cols = "id,chave_acesso,numero,serie,tipo,modelo,emitente_cnpj,emitente_razao_social,emitente_inscricao_estadual,emitente_uf,emitente_regime_tributario,destinatario_cnpj,destinatario_razao_social,destinatario_inscricao_estadual,destinatario_uf,valor_produtos,valor_frete,valor_desconto,valor_total_nota,valor_total_impostos,impostos_detalhados,cfop,cfop_descricao,natureza_operacao,data_emissao,data_autorizacao,status,consolidada,data_consolidacao,observacoes"
# $copyCmd = "\copy $Target ($cols) FROM '$CsvFull' WITH (FORMAT csv, HEADER true)"

Write-Host "» Importando '$([System.IO.Path]::GetFileName($CsvFull))' -> $Target via \copy ..."

& psql $ConnectionString -v ON_ERROR_STOP=1 -c $copyCmd

if ($LASTEXITCODE -ne 0) {
    throw "psql retornou código $LASTEXITCODE — importação falhou."
}

Write-Host "✓ Importação concluída com sucesso."
