from faker import Faker
import pandas as pd
import random
from datetime import datetime, timedelta
import json

fake = Faker('pt_BR')
Faker.seed(42)
random.seed(42)

# Configurações de impostos brasileiros
IMPOSTOS = {
    'ICMS': {'aliquota_range': (7, 18)},
    'IPI': {'aliquota_range': (0, 15)},
    'PIS': {'aliquota_range': (0.65, 1.65)},
    'COFINS': {'aliquota_range': (3, 7.6)},
    'ISS': {'aliquota_range': (2, 5)},
    'CSLL': {'aliquota_range': (9, 9)},
    'IRPJ': {'aliquota_range': (15, 15)}
}

TIPOS_NFE = ['NFe', 'NFCe', 'NFSe']
STATUS = ['Autorizada', 'Cancelada', 'Denegada', 'Rejeitada', 'Consolidada', 'Pendente']
NATUREZA_OPERACAO = [
    'Venda de mercadoria',
    'Venda de mercadoria com ST',
    'Prestação de serviços',
    'Devolução de mercadoria',
    'Remessa para conserto',
    'Venda para consumidor final'
]

CFOP_COMUM = [
    ('5102', 'Venda dentro do estado'),
    ('6102', 'Venda fora do estado'),
    ('5405', 'Venda de produção do estabelecimento em operação com produto sujeito ao regime de substituição tributária'),
    ('5949', 'Outra saída de mercadoria ou prestação de serviço não especificado'),
    ('6108', 'Venda de mercadoria adquirida ou recebida de terceiros destinada a não contribuinte')
]

def gerar_chave_nfe():
    """Gera chave de acesso NFe (44 dígitos)"""
    uf = random.randint(11, 53)
    aamm = datetime.now().strftime('%y%m')
    cnpj = ''.join([str(random.randint(0, 9)) for _ in range(14)])
    modelo = '55'
    serie = str(random.randint(1, 999)).zfill(3)
    numero = str(random.randint(1, 999999)).zfill(9)
    forma_emissao = '1'
    codigo = str(random.randint(1, 99999999)).zfill(8)
    dv = str(random.randint(0, 9))
    
    return f"{uf}{aamm}{cnpj}{modelo}{serie}{numero}{forma_emissao}{codigo}{dv}"

def calcular_impostos(valor_total, regime_tributario):
    """Calcula impostos baseado no regime tributário"""
    impostos = {}
    
    if regime_tributario == 'Simples Nacional':
        # Simples Nacional - alíquota única aproximada
        aliquota_simples = random.uniform(4.5, 16.93)
        impostos['SIMPLES_NACIONAL'] = {
            'aliquota': round(aliquota_simples, 2),
            'valor': round(valor_total * (aliquota_simples / 100), 2)
        }
    else:
        # Lucro Real ou Presumido
        impostos_aplicaveis = random.sample(list(IMPOSTOS.keys()), k=random.randint(3, 5))
        
        for imposto in impostos_aplicaveis:
            aliquota_min, aliquota_max = IMPOSTOS[imposto]['aliquota_range']
            aliquota = round(random.uniform(aliquota_min, aliquota_max), 2)
            valor_imposto = round(valor_total * (aliquota / 100), 2)
            
            impostos[imposto] = {
                'aliquota': aliquota,
                'valor': valor_imposto
            }
    
    total_impostos = sum([imp['valor'] for imp in impostos.values()])
    
    return impostos, round(total_impostos, 2)

def gerar_nfe(id):
    """Gera uma nota fiscal completa"""
    
    # Dados do emitente
    emitente_cnpj = fake.cnpj()
    emitente_razao_social = fake.company()
    emitente_ie = ''.join([str(random.randint(0, 9)) for _ in range(9)])
    emitente_uf = fake.estado_sigla()
    emitente_regime = random.choice(['Simples Nacional', 'Lucro Real', 'Lucro Presumido'])
    
    # Dados do destinatário
    destinatario_cnpj = fake.cnpj()
    destinatario_razao_social = fake.company()
    destinatario_ie = ''.join([str(random.randint(0, 9)) for _ in range(9)])
    destinatario_uf = fake.estado_sigla()
    
    # Dados da NFe
    tipo_nfe = random.choice(TIPOS_NFE)
    numero_nfe = random.randint(1000, 999999)
    serie_nfe = random.randint(1, 10)
    chave_acesso = gerar_chave_nfe()
    
    # Datas
    data_emissao = fake.date_time_between(start_date='-2y', end_date='now')
    data_autorizacao = data_emissao + timedelta(seconds=random.randint(1, 300))
    
    # Valores
    valor_produtos = round(random.uniform(100, 150000), 2)
    valor_frete = round(random.uniform(0, valor_produtos * 0.1), 2) if random.random() > 0.3 else 0
    valor_desconto = round(random.uniform(0, valor_produtos * 0.15), 2) if random.random() > 0.5 else 0
    valor_total = round(valor_produtos + valor_frete - valor_desconto, 2)
    
    # Impostos
    impostos, total_impostos = calcular_impostos(valor_total, emitente_regime)
    
    # Status e consolidação
    status = random.choice(STATUS)
    consolidada = status == 'Consolidada' or (status == 'Autorizada' and random.random() > 0.3)
    
    # CFOP
    cfop, cfop_descricao = random.choice(CFOP_COMUM)
    
    # Natureza da operação
    natureza = random.choice(NATUREZA_OPERACAO)
    
    nfe = {
        'id': id,
        'chave_acesso': chave_acesso,
        'numero': numero_nfe,
        'serie': serie_nfe,
        'tipo': tipo_nfe,
        'modelo': '55' if tipo_nfe == 'NFe' else '65',
        
        # Emitente
        'emitente_cnpj': emitente_cnpj,
        'emitente_razao_social': emitente_razao_social,
        'emitente_inscricao_estadual': emitente_ie,
        'emitente_uf': emitente_uf,
        'emitente_regime_tributario': emitente_regime,
        
        # Destinatário
        'destinatario_cnpj': destinatario_cnpj,
        'destinatario_razao_social': destinatario_razao_social,
        'destinatario_inscricao_estadual': destinatario_ie,
        'destinatario_uf': destinatario_uf,
        
        # Valores
        'valor_produtos': valor_produtos,
        'valor_frete': valor_frete,
        'valor_desconto': valor_desconto,
        'valor_total_nota': valor_total,
        'valor_total_impostos': total_impostos,
        
        # Impostos detalhados
        'impostos_detalhados': json.dumps(impostos, ensure_ascii=False),
        
        # Operação
        'cfop': cfop,
        'cfop_descricao': cfop_descricao,
        'natureza_operacao': natureza,
        
        # Datas
        'data_emissao': data_emissao.strftime('%Y-%m-%d %H:%M:%S'),
        'data_autorizacao': data_autorizacao.strftime('%Y-%m-%d %H:%M:%S'),
        
        # Status
        'status': status,
        'consolidada': consolidada,
        'data_consolidacao': (data_autorizacao + timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d') if consolidada else None,
        
        # Informações adicionais
        'observacoes': fake.text(max_nb_chars=200) if random.random() > 0.7 else None
    }
    
    return nfe


def salvar_em_todos_formatos(dados, nome_base='nfes_amostra'):
    """Salva os dados em CSV, Excel, JSON e JSONL"""
    
    df = pd.DataFrame(dados)
    
    # CSV
    df.to_csv(f'{nome_base}.csv', index=False, encoding='utf-8-sig')
    print(f"✅ CSV gerado: {nome_base}.csv")
    
    # Excel
    df.to_excel(f'{nome_base}.xlsx', index=False)
    print(f"✅ Excel gerado: {nome_base}.xlsx")
    
    # JSON
    with open(f'{nome_base}.json', 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    print(f"✅ JSON gerado: {nome_base}.json")
    
    # JSONL
    with open(f'{nome_base}.jsonl', 'w', encoding='utf-8') as f:
        for registro in dados:
            f.write(json.dumps(registro, ensure_ascii=False) + '\n')
    print(f"✅ JSONL gerado: {nome_base}.jsonl")
    
    return df
    
    
# Gerar base de dados
print("Gerando base de dados de NFe...")
quantidade_nfes = int(input('Informe a quantidade de notas que devem ser geradas: ')) # 10  # Ajuste conforme necessário

nfes = [gerar_nfe(i+1) for i in range(quantidade_nfes)]

# Salvar em diferentes formatos
df = pd.DataFrame(nfes)

df_total_records = len(df)

# CSV
data_hoje = datetime.now().strftime('%Y%m%d-%H%M%S')
df.to_csv(f".\\sample\\nfes_amostra_{data_hoje} [{df_total_records}].csv", index=False, encoding='utf-8-sig')
print(f"✅ Arquivo CSV gerado: nfes_amostra_{data_hoje}.csv ({df_total_records} registros)")

# Excel
df.to_excel(f".\\sample\\nfes_amostra_{data_hoje} [{df_total_records}].xlsx", index=False)
print(f"✅ Arquivo Excel gerado: nfes_amostra_{data_hoje}.xlsx")

# JSON
with open(f".\\sample\\nfes_amostra_{data_hoje} [{df_total_records}].json", 'w', encoding='utf-8') as f:
    json.dump(nfes, f, ensure_ascii=False, indent=2)
print(f"✅ Arquivo JSON gerado: nfes_amostra_{data_hoje}.json")

# JSONL (JSON Lines) - Um registro por linha
# df.to_json(f".\\sample\\nfes_amostra_{data_hoje}.jsonl", orient='records', lines=True, force_ascii=False)
with open(f".\\sample\\nfes_amostra_{data_hoje} [{df_total_records}].jsonl", 'w', encoding='utf-8') as f:
    for nfe in nfes:
        f.write(json.dumps(nfe, ensure_ascii=False) + '\n')
print(f"✅ Arquivo JSONL gerado: nfes_amostra_{data_hoje}.jsonl")



# Estatísticas
print("\n📊 Estatísticas da base gerada:")
print(f"Total de NFes: {df_total_records}")
print(f"Valor total: R$ {df['valor_total_nota'].sum():,.2f}")
print(f"Total de impostos: R$ {df['valor_total_impostos'].sum():,.2f}")
print(f"\nDistribuição por status:")
print(df['status'].value_counts())
print(f"\nDistribuição por regime tributário:")
print(df['emitente_regime_tributario'].value_counts())

"""
📁 data/
├── 📄 nfes_raw.jsonl          # Dataset completo (JSONL)
├── 📄 nfes_summary.csv        # Resumo para análises rápidas
├── 📄 nfes_schema.json        # Schema/metadados da estrutura
└── 📄 nfes_sample_10.json     # Amostra para testes com LLM

nfes_schema.json — LLM entende a estrutura antes de analisar
"""