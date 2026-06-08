CREATE TABLE notas_fiscais (
    id              INT AUTO_INCREMENT PRIMARY KEY  COMMENT 'Identificador único da nota fiscal',
    chave_acesso    VARCHAR(44) NOT NULL             COMMENT 'Chave de acesso NFe com 44 dígitos',
    numero          INT NOT NULL                     COMMENT 'Número sequencial da nota fiscal',
    serie           INT NOT NULL                     COMMENT 'Série da nota fiscal (001 a 999)',
    tipo            ENUM('NFe','NFCe','NFSe')        COMMENT 'Tipo do documento fiscal (NFe, NFCe, NFSe)',
	modelo			INT NOT NULL                     COMMENT 'Número do modelo da nota fiscal',

    -- Emitente
    emitente_cnpj           	VARCHAR(18) NOT NULL     COMMENT 'CNPJ do emitente no formato XX.XXX.XXX/XXXX-XX',
    emitente_razao_social   	VARCHAR(200) NOT NULL    COMMENT 'Razão social do emitente',
    emitente_inscricao_estadual VARCHAR(20)              COMMENT 'Inscrição estadual do emitente',
    emitente_uf             	CHAR(2)                  COMMENT 'UF do emitente (ex: SP, RJ, MG)',
    emitente_regime_tributario  ENUM(
									'Simples Nacional',
									'Lucro Real',
									'Lucro Presumido'
								) 						 COMMENT 'Regime tributário do emitente (Simples Nacional, Lucro Real, Lucro Presumido)',

    -- Destinatário
    destinatario_cnpj           VARCHAR(18)          COMMENT 'CNPJ do destinatário no formato XX.XXX.XXX/XXXX-XX',
    destinatario_razao_social   VARCHAR(200)         COMMENT 'Razão social do destinatário',
	destinatario_inscricao_estadual VARCHAR(20)      COMMENT 'Inscrição estadual do destinatário',
    destinatario_uf             CHAR(2)              COMMENT 'UF do destinatário (ex: SP, RJ, MG)',

    -- Valores
    valor_produtos      DECIMAL(15,2) NOT NULL       COMMENT 'Valor total dos produtos sem impostos',
    valor_frete         DECIMAL(15,2) DEFAULT 0      COMMENT 'Valor do frete cobrado na operação',
    valor_desconto      DECIMAL(15,2) DEFAULT 0      COMMENT 'Valor total de descontos aplicados',
    valor_total_nota    DECIMAL(15,2) NOT NULL       COMMENT 'Valor total da nota (produtos + frete - desconto)',
    valor_total_impostos DECIMAL(15,2) NOT NULL      COMMENT 'Soma de todos os impostos incidentes',

    -- Impostos
    impostos_detalhados JSON                         COMMENT 'JSON com detalhamento de cada imposto: tipo, alíquota e valor',

    -- Operação
    cfop                VARCHAR(4)                   COMMENT 'Código Fiscal de Operações e Prestações',
    cfop_descricao      VARCHAR(200)                 COMMENT 'Descrição do CFOP utilizado',
    natureza_operacao   VARCHAR(100)                 COMMENT 'Descrição da natureza da operação (ex: Venda de mercadoria)',

    -- Datas
    data_emissao        DATETIME NOT NULL            COMMENT 'Data e hora de emissão da nota fiscal',
    data_autorizacao    DATETIME                     COMMENT 'Data e hora de autorização pela SEFAZ',

    -- Status
    status              ENUM(
                            'Autorizada',
                            'Cancelada',
                            'Denegada',
                            'Rejeitada',
                            'Consolidada',
                            'Pendente'
                        ) NOT NULL                   COMMENT 'Status atual da nota fiscal na SEFAZ (Autorizada, Cancelada, Denegada, Rejeitada, Consolidada, Pendente)',
    consolidada         BOOLEAN DEFAULT FALSE        COMMENT 'Indica se a nota foi consolidada contabilmente',
    data_consolidacao   DATE                         COMMENT 'Data em que a nota foi consolidada',

    observacoes         TEXT                         COMMENT 'Informações complementares da nota fiscal',
    created_at          TIMESTAMP DEFAULT NOW()      COMMENT 'Data de inclusão do registro na base'

) COMMENT = 'Tabela principal de armazenamento das Notas Fiscais Eletrônicas';


-- Adicionar comentário depois que a tabela já existe:
ALTER TABLE notas_fiscais 
    MODIFY COLUMN valor_total_nota DECIMAL(15,2) NOT NULL 
    COMMENT 'Valor total da nota (produtos + frete - desconto)';