-- Criação das tabelas
CREATE TABLE empresas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cnpj VARCHAR(18) UNIQUE NOT NULL,
    razao_social VARCHAR(200) NOT NULL,
    inscricao_estadual VARCHAR(20),
    uf CHAR(2),
    regime_tributario ENUM('Simples Nacional', 'Lucro Real', 'Lucro Presumido'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE notas_fiscais (
    id INT AUTO_INCREMENT PRIMARY KEY,
    chave_acesso VARCHAR(44) UNIQUE NOT NULL,
    numero INT NOT NULL,
    serie INT NOT NULL,
    tipo ENUM('NFe', 'NFCe', 'NFSe'),
    modelo VARCHAR(2),
    
    emitente_id INT NOT NULL,
    destinatario_id INT NOT NULL,
    
    valor_produtos DECIMAL(15, 2) NOT NULL,
    valor_frete DECIMAL(15, 2) DEFAULT 0,
    valor_desconto DECIMAL(15, 2) DEFAULT 0,
    valor_total_nota DECIMAL(15, 2) NOT NULL,
    valor_total_impostos DECIMAL(15, 2) NOT NULL,
    
    cfop VARCHAR(4),
    cfop_descricao VARCHAR(200),
    natureza_operacao VARCHAR(100),
    
    data_emissao DATETIME NOT NULL,
    data_autorizacao DATETIME,
    
    status ENUM('Autorizada', 'Cancelada', 'Denegada', 'Rejeitada', 'Consolidada', 'Pendente'),
    consolidada BOOLEAN DEFAULT FALSE,
    data_consolidacao DATE,
    
    observacoes TEXT,
    
    FOREIGN KEY (emitente_id) REFERENCES empresas(id),
    FOREIGN KEY (destinatario_id) REFERENCES empresas(id),
    
    INDEX idx_data_emissao (data_emissao),
    INDEX idx_status (status),
    INDEX idx_emitente (emitente_id),
    INDEX idx_consolidada (consolidada)
);

CREATE TABLE impostos_nfe (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nfe_id INT NOT NULL,
    tipo_imposto VARCHAR(50) NOT NULL,
    aliquota DECIMAL(5, 2) NOT NULL,
    base_calculo DECIMAL(15, 2),
    valor_imposto DECIMAL(15, 2) NOT NULL,
    
    FOREIGN KEY (nfe_id) REFERENCES notas_fiscais(id) ON DELETE CASCADE,
    INDEX idx_tipo_imposto (tipo_imposto)
);