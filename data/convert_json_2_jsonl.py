import json
import os

def json_para_jsonl(
    arquivo_entrada: str,
    arquivo_saida: str = None,
    encoding: str = 'utf-8'
) -> str:
    """
    Converte um arquivo JSON para o formato JSONL (JSON Lines).

    Parâmetros:
    -----------
    arquivo_entrada : str
        Caminho do arquivo JSON de entrada
    arquivo_saida : str, opcional
        Caminho do arquivo JSONL de saída.
        Se não informado, usa o mesmo nome do arquivo de entrada com extensão .jsonl
    encoding : str, opcional
        Encoding do arquivo (padrão: utf-8)

    Retorna:
    --------
    str : Caminho do arquivo JSONL gerado

    Exemplos:
    ---------
    >>> json_para_jsonl('nfes_amostra.json')
    >>> json_para_jsonl('nfes_amostra.json', 'nfes_saida.jsonl')
    """

    # Valida se o arquivo de entrada existe
    if not os.path.exists(arquivo_entrada):
        raise FileNotFoundError(f"❌ Arquivo não encontrado: {arquivo_entrada}")

    # Valida se a extensão do arquivo de entrada é .json
    if not arquivo_entrada.lower().endswith('.json'):
        raise ValueError(f"❌ Arquivo de entrada deve ser .json: {arquivo_entrada}")

    # Define o nome do arquivo de saída automaticamente se não informado
    if arquivo_saida is None:
        arquivo_saida = arquivo_entrada.replace('.json', '.jsonl')

    try:
        # Lê o arquivo JSON
        print(f"📂 Lendo arquivo: {arquivo_entrada}")
        with open(arquivo_entrada, 'r', encoding=encoding) as f:
            dados = json.load(f)

        # Valida se o JSON é uma lista
        if not isinstance(dados, list):
            raise TypeError(
                f"❌ O arquivo JSON deve conter uma lista de registros.\n"
                f"   Tipo encontrado: {type(dados).__name__}"
            )

        # Converte para JSONL
        print(f"🔄 Convertendo {len(dados)} registros para JSONL...")
        with open(arquivo_saida, 'w', encoding=encoding) as f:
            for registro in dados:
                f.write(json.dumps(registro, ensure_ascii=False) + '\n')

        # Valida o arquivo gerado
        tamanho_entrada = os.path.getsize(arquivo_entrada) / 1024  # KB
        tamanho_saida   = os.path.getsize(arquivo_saida)   / 1024  # KB

        print(f"✅ Conversão concluída com sucesso!")
        print(f"   📄 Entrada : {arquivo_entrada} ({tamanho_entrada:.1f} KB)")
        print(f"   📄 Saída   : {arquivo_saida}   ({tamanho_saida:.1f} KB)")
        print(f"   📊 Registros convertidos: {len(dados)}")

        return arquivo_saida

    except json.JSONDecodeError as e:
        raise ValueError(f"❌ Erro ao ler o JSON: {e}")


def validar_jsonl(arquivo: str, encoding: str = 'utf-8') -> bool:
    """
    Valida se um arquivo JSONL foi gerado corretamente.

    Parâmetros:
    -----------
    arquivo : str
        Caminho do arquivo JSONL
    encoding : str, opcional
        Encoding do arquivo (padrão: utf-8)

    Retorna:
    --------
    bool : True se o arquivo é válido, False caso contrário
    """

    print(f"\n🔍 Validando arquivo JSONL: {arquivo}")

    erros        = []
    total_linhas = 0

    with open(arquivo, 'r', encoding=encoding) as f:
        for num_linha, linha in enumerate(f, start=1):
            linha = linha.strip()
            if not linha:
                continue
            try:
                json.loads(linha)
                total_linhas += 1
            except json.JSONDecodeError as e:
                erros.append(f"Linha {num_linha}: {e}")

    if erros:
        print(f"❌ Arquivo inválido! {len(erros)} erro(s) encontrado(s):")
        for erro in erros[:5]:  # Mostra apenas os 5 primeiros erros
            print(f"   {erro}")
        return False

    print(f"✅ Arquivo JSONL válido!")
    print(f"   📊 Total de registros: {total_linhas}")

    # Preview dos primeiros registros
    print(f"\n👀 Preview dos 2 primeiros registros:")
    with open(arquivo, 'r', encoding=encoding) as f:
        for i, linha in enumerate(f):
            if i >= 2:
                break
            registro = json.loads(linha)
            print(f"\n   Registro {i+1}:")
            print(f"   {json.dumps(registro, indent=3, ensure_ascii=False)[:300]}...")

    return True


# ─── Execução ──────────────────────────────────────────────────────────────────

if __name__ == '__main__':

    # Converte o arquivo
    # path_arquivo_entrada="nfes_amostra_20260607-045444 [100000].json"
    path_arquivo_entrada=str(input('Nome arquivo json: ')),
    # path_arquivo_saida="nfes_amostra_20260607-045444 [100000].jsonl"
    path_arquivo_saida=str(input('Nome arquivo jsonl: '))
        
    arquivo_jsonl = json_para_jsonl(
        arquivo_entrada=path_arquivo_entrada,
        arquivo_saida=path_arquivo_saida
    )

    # Valida o arquivo gerado
    validar_jsonl(arquivo_jsonl)