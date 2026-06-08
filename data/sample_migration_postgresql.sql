CREATE TABLE notas_fiscais (
    id                      SERIAL PRIMARY KEY,
    chave_acesso            VARCHAR(44) NOT NULL,
    numero                  INT NOT NULL,
    serie                   INT NOT NULL,
    tipo                    VARCHAR(5),
	modelo					INT NOT NULL,
    emitente_cnpj           VARCHAR(18) NOT NULL,
    emitente_razao_social   VARCHAR(200) NOT NULL,
    emitente_inscricao_estadual VARCHAR(20),
    emitente_uf             CHAR(2),
    emitente_regime_tributario         VARCHAR(30),
    destinatario_cnpj       VARCHAR(18),
    destinatario_razao_social VARCHAR(200),
	destinatario_inscricao_estadual
    destinatario_uf         CHAR(2),
    valor_produtos          NUMERIC(15,2) NOT NULL,
    valor_frete             NUMERIC(15,2) DEFAULT 0,
    valor_desconto          NUMERIC(15,2) DEFAULT 0,
    valor_total_nota        NUMERIC(15,2) NOT NULL,
    valor_total_impostos    NUMERIC(15,2) NOT NULL,
    impostos_detalhados     JSONB,
    cfop                    VARCHAR(4),
    cfop_descricao          VARCHAR(200),
    natureza_operacao       VARCHAR(100),
    data_emissao            TIMESTAMP NOT NULL,
    data_autorizacao        TIMESTAMP,
    status                  VARCHAR(15),
    consolidada             BOOLEAN DEFAULT FALSE,
    data_consolidacao       DATE,
    observacoes             TEXT,
    created_at              TIMESTAMP DEFAULT NOW()
);

-- Comentário na tabela
COMMENT ON TABLE notas_fiscais IS 
    'Tabela principal de armazenamento das Notas Fiscais Eletrônicas';

-- Comentários nas colunas
COMMENT ON COLUMN notas_fiscais.id IS 
    'Identificador único da nota fiscal';

COMMENT ON COLUMN notas_fiscais.chave_acesso IS 
    'Chave de acesso NFe com 44 dígitos';

COMMENT ON COLUMN notas_fiscais.numero IS 
    'Número sequencial da nota fiscal';

COMMENT ON COLUMN notas_fiscais.tipo IS 
    'Tipo do documento: NFe, NFCe ou NFSe';
	
COMMENT ON COLUMN notas_fiscais.modelo IS 
    'Número do modelo da nota fiscal';

COMMENT ON COLUMN notas_fiscais.emitente_cnpj IS 
    'CNPJ do emitente no formato XX.XXX.XXX/XXXX-XX';

COMMENT ON COLUMN notas_fiscais.emitente_regime_tributario IS 
    'Regime tributário: Simples Nacional, Lucro Real ou Lucro Presumido';

COMMENT ON COLUMN notas_fiscais.valor_produtos IS 
    'Valor total dos produtos sem impostos';

COMMENT ON COLUMN notas_fiscais.valor_total_nota IS 
    'Valor total da nota (produtos + frete - desconto)';

COMMENT ON COLUMN notas_fiscais.valor_total_impostos IS 
    'Soma de todos os impostos incidentes';

COMMENT ON COLUMN notas_fiscais.impostos_detalhados IS 
    'JSON com detalhamento de cada imposto: tipo, alíquota e valor';

COMMENT ON COLUMN notas_fiscais.cfop IS 
    'Código Fiscal de Operações e Prestações';

COMMENT ON COLUMN notas_fiscais.status IS 
    'Status atual: Autorizada, Cancelada, Denegada, Rejeitada, Consolidada ou Pendente';

COMMENT ON COLUMN notas_fiscais.consolidada IS 
    'Indica se a nota foi consolidada contabilmente';

-- Consultar os comentários
SELECT 
    column_name,
    col_description(
        (table_schema || '.' || table_name)::regclass, 
        ordinal_position
    ) AS comentario
FROM information_schema.columns
WHERE table_name = 'notas_fiscais'
ORDER BY ordinal_position;