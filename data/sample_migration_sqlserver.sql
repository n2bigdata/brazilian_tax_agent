CREATE TABLE nfes_amostra (
    id                              BIGINT IDENTITY(1,1) PRIMARY KEY,
    chave_acesso                    VARCHAR(44) NOT NULL,
    numero                          BIGINT NOT NULL,
    serie                           SMALLINT NOT NULL,
    tipo                            VARCHAR(5),
    modelo                          INT NOT NULL,
    emitente_cnpj                   VARCHAR(18) NOT NULL,
    emitente_razao_social           VARCHAR(200) NOT NULL,
    emitente_inscricao_estadual     VARCHAR(20),
    emitente_uf                     CHAR(2),
    emitente_regime_tributario      VARCHAR(30),
    destinatario_cnpj               VARCHAR(18),
    destinatario_razao_social       VARCHAR(200),
    destinatario_inscricao_estadual VARCHAR(20),
    destinatario_uf                 CHAR(2),
    valor_produtos                  DECIMAL(15,2) NOT NULL,
    valor_frete                     DECIMAL(15,2) DEFAULT 0,
    valor_desconto                  DECIMAL(15,2) DEFAULT 0,
    valor_total_nota                DECIMAL(15,2) NOT NULL,
    valor_total_impostos            DECIMAL(15,2) NOT NULL,
    impostos_detalhados             NVARCHAR(MAX),
    cfop                            VARCHAR(4),
    cfop_descricao                  VARCHAR(200),
    natureza_operacao               VARCHAR(100),
    data_emissao                    DATETIME NOT NULL,
    data_autorizacao                DATETIME,
    status                          VARCHAR(15),
    consolidada                     BIT DEFAULT 0,
    data_consolidacao               DATE,
    observacoes                     NVARCHAR(MAX),
    created_at                      DATETIME DEFAULT GETDATE()
);
GO

-- Comentário na tabela
EXEC sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Tabela principal de armazenamento das Notas Fiscais Eletrônicas',
    @level0type = N'Schema', @level0name = 'dbo',
    @level1type = N'Table',  @level1name = 'nfes_amostra';
GO

-- Comentários nas colunas
EXEC sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Identificador único da nota fiscal',
    @level0type = N'Schema', @level0name = 'dbo',
    @level1type = N'Table',  @level1name = 'nfes_amostra',
    @level2type = N'Column', @level2name = 'id';
GO

EXEC sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Chave de acesso NFe com 44 dígitos',
    @level0type = N'Schema', @level0name = 'dbo',
    @level1type = N'Table',  @level1name = 'nfes_amostra',
    @level2type = N'Column', @level2name = 'chave_acesso';
GO

EXEC sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Valor total da nota (produtos + frete - desconto)',
    @level0type = N'Schema', @level0name = 'dbo',
    @level1type = N'Table',  @level1name = 'nfes_amostra',
    @level2type = N'Column', @level2name = 'valor_total_nota';
GO

-- Consultar os comentários
SELECT
    c.name AS coluna,
    ep.value AS comentario
FROM sys.columns c
LEFT JOIN sys.extended_properties ep
    ON ep.major_id = c.object_id
    AND ep.minor_id = c.column_id
    AND ep.name = 'MS_Description'
WHERE c.object_id = OBJECT_ID('nfes_amostra')
ORDER BY c.column_id;
