# 🧾 Laudo de Auditoria Fiscal — Amostra de NF-e

**Documento analisado:** `nfes_amostra_20260607-050236 [100].csv` · **Registros:** 100
**Base normativa de referência:** DDL `sample_migration_mysql.sql` + dicionário `<nfes_schema>`
**Data da análise:** 08/06/2026 · **Responsável:** Auditoria de Tributos (Claude)

---

## 1. Sumário Executivo

| Indicador | Valor |
|---|---:|
| Valor total das notas | **R$ 6.607.649,41** |
| Tributos declarados | **R$ 1.620.968,49** |
| Carga tributária média | **24,5%** |
| Notas com ≥1 irregularidade | **96 de 100 (96%)** |
| Ocorrências de irregularidade | **209** |

> ⚠️ **Achado de maior materialidade:** **R$ 1.030.116,05** (63,5% de todo o tributo da amostra) está destacado em **61 documentos sem eficácia fiscal** (Cancelada / Rejeitada / Denegada).

---

## 2. Controles de integridade — APROVADOS ✅

A escrituração aritmética da amostra é **sólida**. Passaram em 100%:

- **Chave de acesso** — todas com 44 dígitos numéricos;
- **Composição do total** — `produtos + frete − desconto = valor_total_nota` em todas as notas;
- **Somatório de tributos** — `Σ impostos_detalhados = valor_total_impostos` (casamento exato);
- **Alíquota × base** — todos os 302 lançamentos batem com **base = `valor_total_nota`** (100%);
- **Regime × tributo** — coerência total: Simples Nacional → DAS unificado (`SIMPLES_NACIONAL`) nas 37 notas; Lucro Real/Presumido → tributos segregados (ICMS, IPI, PIS, COFINS, IRPJ, CSLL);
- Sem valores negativos, sem tributo maior que a nota, consolidação com data presente.

### Arrecadação por tributo (todas as notas)

| Tributo | Notas | Valor (R$) |
|---|---:|---:|
| IRPJ | 38 | 365.329,64 |
| ICMS | 38 | 300.595,74 |
| SIMPLES_NACIONAL | 37 | 270.787,04 |
| CSLL | 42 | 245.496,34 |
| IPI | 37 | 174.806,53 |
| COFINS | 36 | 125.223,85 |
| ISS | 42 | 112.166,50 |
| PIS | 32 | 26.562,85 |

---

## 3. Irregularidades apuradas (por gravidade)

| # | Achado | Notas | Gravidade |
|---|---|---:|:---:|
| 1 | Tributo destacado em documento **sem eficácia** (Cancelada/Rejeitada/Denegada) | 61 | 🔴 Crítico |
| 2 | **NFe/NFCe (mercadoria) com ISS** — imposto de serviço em doc. de mercadoria | 26 | 🟠 Alto |
| 3 | **NFSe (serviço) com ICMS** — imposto de mercadoria em doc. de serviço | 13 | 🟠 Alto |
| 4 | **Tipo ≠ modelo**: modelo 65 (NFC-e) rotulado como "NFSe" | 42 | 🟠 Alto |
| 5 | **CFOP 5xxx (interno) em operação interestadual** (UF emit. ≠ UF dest.) | 53 | 🟡 Médio |
| 6 | **CFOP 6xxx (interestadual) em operação interna** (mesma UF) | 4 | 🟡 Médio |
| 7 | **Natureza "Devolução" com CFOP de saída/venda** (deveria ser entrada 1xxx/2xxx) | 10 | 🟡 Médio |

### Detalhamento dos achados

**🔴 1. Documentos sem eficácia com tributo (R$ 1,03 mi).**
Ex.: NF id=1 (Cancelada, R$ 43.876,71), id=2 (Rejeitada, R$ 25.375,26). Documento cancelado/denegado/rejeitado **não constitui fato gerador** — o tributo nele destacado não é devido nem gera crédito ao destinatário. Risco de cômputo indevido de débito/crédito de ICMS/IPI.

Distribuição do tributo por status:

| Status | Notas | Tributo (R$) | Eficácia fiscal |
|---|---:|---:|:---:|
| Rejeitada | 27 | 336.355,99 | ❌ Sem efeito |
| Cancelada | 23 | 485.836,48 | ❌ Sem efeito |
| Denegada | 11 | 207.923,58 | ❌ Sem efeito |
| Autorizada | 14 | 232.440,06 | ✅ Com efeito |
| Pendente | 13 | 211.725,59 | ⏳ Provisório |
| Consolidada | 12 | 146.686,79 | ✅ Com efeito |

**🟠 2 e 3. Incompatibilidade tributo × natureza do documento.**
ISS (municipal, sobre serviços) coexistindo com NF-e/NFC-e de mercadoria (id=8, 12, 14, 23…), e ICMS (estadual, sobre circulação de mercadoria) em documento de serviço (id=4, 10, 20, 24…). São fatos geradores distintos e mutuamente excludentes na operação apresentada.

**🟠 4. Erro de classificação documental.**
42 registros têm `modelo = 65` mas `tipo = NFSe`. O **modelo 65 é NFC-e** (consumidor final); a NFS-e é documento municipal e **não usa os modelos SEFAZ 55/65**. Classificação fiscal inconsistente.

**🟡 5 a 7. Coerência da operação (CFOP/UF/natureza).**
O CFOP define o regime de ICMS (interno vs. interestadual/DIFAL). 53 notas usam CFOP interno em operação entre UFs diferentes (ex.: id=1 `5102` AL→PI; id=10 `5405` RJ→CE) e 4 o inverso. Outras 10 declaram "Devolução de mercadoria" com CFOP de venda/saída.

---

## 4. Observações sobre metadados (não-conformidades documentais)

- **Período divergente:** o `<nfes_schema>` declara *2022–2024*, mas as emissões da amostra concentram-se em **mar–mai/2025**.
- **Status ausente no dicionário:** o DDL e os dados incluem **"Rejeitada"**, não listada no `<nfes_schema>`.
- **Base de cálculo única:** todos os tributos incidem sobre `valor_total_nota`. É uma simplificação — na prática ICMS, ISS, IPI e PIS/COFINS possuem **bases de cálculo próprias**.

---

## 5. Conclusão e recomendações

A amostra é **aritmeticamente consistente**, porém apresenta **inconsistências fiscais estruturais** que, em fiscalização real, ensejariam intimação/auto:

1. **Glosa/segregação imediata** dos R$ 1,03 mi de tributos em documentos sem eficácia (achado 1).
2. **Revisão da modelagem documento ↔ tributo** (achados 2–4): vincular ISS exclusivamente a NFS-e e ICMS a NFe/NFC-e; corrigir o rótulo do modelo 65.
3. **Validação CFOP × UF × natureza** na origem (achados 5–7), idealmente como *constraint* na ingestão.
4. **Alinhar metadados** (período, status "Rejeitada", base de cálculo) entre `<nfes_schema>`, DDL e dados.

---

## 6. Artefatos gerados

Localizados em `data\sample\`:

- `audit_fiscal.py` — validador reexecutável (19 regras fiscais);
- `achados_detalhe.txt` — lista completa nota a nota.

---

*Relatório gerado por auditoria automatizada sobre amostra de 100 NF-e. Metodologia: validação de integridade aritmética, consistência tributária (regime/tributo/documento), coerência de operação (CFOP/UF/natureza) e conformidade de status.*
