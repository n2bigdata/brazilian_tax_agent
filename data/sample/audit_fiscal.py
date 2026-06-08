# -*- coding: utf-8 -*-
"""Auditoria fiscal da amostra de NFes (100 registros)."""
import sys
sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
import json
from collections import Counter, defaultdict

CSV = r"C:\Dropbox\UP\PROJECTs\_active\dev\n2bigdata\brazilian_tax_agent\data\sample\nfes_amostra_20260607-050236 [100].csv"

df = pd.read_csv(CSV, dtype=str, keep_default_na=False)
N = len(df)
print(f"=== REGISTROS CARREGADOS: {N} ===\n")

def to_f(x):
    try:
        return float(x)
    except:
        return None

# Parse impostos JSON
def parse_imp(s):
    if not s or s.strip() == "":
        return {}
    try:
        return json.loads(s)
    except Exception:
        return None

findings = defaultdict(list)  # categoria -> lista de (id, descricao)

for _, r in df.iterrows():
    rid = r["id"]
    chave = r["chave_acesso"]
    tipo = r["tipo"]
    modelo = r["modelo"]
    regime = r["emitente_regime_tributario"]
    em_uf = r["emitente_uf"]
    dest_uf = r["destinatario_uf"]
    vprod = to_f(r["valor_produtos"])
    vfrete = to_f(r["valor_frete"])
    vdesc = to_f(r["valor_desconto"])
    vtot = to_f(r["valor_total_nota"])
    vimp = to_f(r["valor_total_impostos"])
    cfop = r["cfop"]
    cfop_desc = r["cfop_descricao"]
    natop = r["natureza_operacao"]
    status = r["status"]
    consol = r["consolidada"]
    dconsol = r["data_consolidacao"]
    imp = parse_imp(r["impostos_detalhados"])

    # 1. Chave de acesso 44 digitos numericos
    if not (chave.isdigit() and len(chave) == 44):
        findings["chave_invalida"].append((rid, f"len={len(chave)}"))

    # 2. Aritmetica do total: produtos + frete - desconto = total
    if None not in (vprod, vfrete, vdesc, vtot):
        calc = round(vprod + vfrete - vdesc, 2)
        if abs(calc - vtot) > 0.02:
            findings["total_inconsistente"].append((rid, f"calc={calc} vs nota={vtot} (dif={round(vtot-calc,2)})"))

    # 3. Soma impostos detalhados == valor_total_impostos
    if imp is None:
        findings["json_imposto_invalido"].append((rid, "JSON malformado"))
    elif imp:
        soma = round(sum(to_f(v.get("valor", 0)) or 0 for v in imp.values()), 2)
        if vimp is not None and abs(soma - vimp) > 0.02:
            findings["soma_impostos_divergente"].append((rid, f"soma_detalhe={soma} vs total={vimp} (dif={round(vimp-soma,2)})"))
        # 3b. aliquota * base ~= valor. Base efetiva da amostra = valor_total_nota
        for t, v in imp.items():
            al = to_f(v.get("aliquota"))
            vl = to_f(v.get("valor"))
            if al is not None and vl is not None and vtot:
                esp = round(vtot * al / 100, 2)
                # tolerancia 1% do valor ou R$1
                if abs(esp - vl) > max(1.0, 0.02*abs(vl)) and vl > 0:
                    findings["aliquota_x_valor"].append((rid, f"{t}: aliq {al}% sobre total {vtot} = {esp}, mas declarado {vl}"))

    # 4. Carga tributaria > valor da nota (impossivel)
    if vimp is not None and vtot is not None and vtot > 0 and vimp > vtot:
        findings["imposto_maior_que_nota"].append((rid, f"imp={vimp} > nota={vtot}"))

    # 5. Regime Simples Nacional deve ter SIMPLES_NACIONAL unificado
    if imp:
        keys = set(imp.keys())
        if regime == "Simples Nacional":
            if "SIMPLES_NACIONAL" not in keys:
                findings["simples_sem_das"].append((rid, f"impostos={sorted(keys)}"))
            elif len(keys) > 1:
                findings["simples_com_extra"].append((rid, f"impostos={sorted(keys)}"))
        else:
            # Lucro Real/Presumido NAO deve ter SIMPLES_NACIONAL
            if "SIMPLES_NACIONAL" in keys:
                findings["regime_normal_com_simples"].append((rid, f"{regime} declarou SIMPLES_NACIONAL"))

    # 6. Tipo de documento x modelo (55=NFe, 65=NFCe, NFSe=servico)
    modelo_map = {"55": "NFe", "65": "NFCe"}
    if modelo in modelo_map and tipo != modelo_map[modelo]:
        findings["tipo_modelo_divergente"].append((rid, f"modelo {modelo} deveria ser {modelo_map[modelo]}, mas tipo={tipo}"))

    # 7. NFSe (servico) deve ter ISS, nao ICMS; NFe mercadoria com ICMS
    if imp:
        keys = set(imp.keys())
        if tipo == "NFSe":
            if "ICMS" in keys:
                findings["nfse_com_icms"].append((rid, "Serviço (NFSe) com ICMS (imposto de mercadoria)"))
        if tipo in ("NFe", "NFCe"):
            if "ISS" in keys:
                findings["mercadoria_com_iss"].append((rid, f"{tipo} (mercadoria) com ISS (imposto de serviço)"))

    # 8. CFOP x UF (5xxx=interno mesmo estado; 6xxx=interestadual)
    if cfop and len(cfop) == 4 and em_uf and dest_uf:
        prefixo = cfop[0]
        mesmo_estado = (em_uf == dest_uf)
        if prefixo == "5" and not mesmo_estado:
            findings["cfop_uf_interestadual"].append((rid, f"CFOP {cfop} (interno) mas {em_uf}->{dest_uf}"))
        if prefixo == "6" and mesmo_estado:
            findings["cfop_uf_interno"].append((rid, f"CFOP {cfop} (interestadual) mas {em_uf}->{dest_uf}"))

    # 9. CFOP x natureza (devolucao deveria ser entrada 1xxx/2xxx)
    if cfop and natop:
        if "Devolução" in natop and cfop[0] in ("5", "6"):
            findings["devolucao_cfop_saida"].append((rid, f"Natureza '{natop}' com CFOP de saída {cfop} ({cfop_desc})"))

    # 10. Status x impostos: notas Cancelada/Rejeitada/Denegada nao geram tributo
    if status in ("Cancelada", "Rejeitada", "Denegada") and vimp and vimp > 0:
        findings["status_invalido_com_imposto"].append((rid, f"Status {status} com imposto R${vimp}"))

    # 11. Consolidada x data_consolidacao
    if consol == "True" and not dconsol:
        findings["consolidada_sem_data"].append((rid, "consolidada=True sem data_consolidacao"))
    if status == "Consolidada" and consol != "True":
        findings["status_consol_flag_off"].append((rid, f"status=Consolidada mas flag consolidada={consol}"))

    # 12. valores negativos
    for nome, val in [("produtos", vprod), ("frete", vfrete), ("desconto", vdesc), ("total", vtot), ("impostos", vimp)]:
        if val is not None and val < 0:
            findings["valor_negativo"].append((rid, f"{nome}={val}"))

# ---------- RELATORIO ----------
print("=" * 70)
print("ACHADOS DA AUDITORIA (contagem por categoria)")
print("=" * 70)
ordem = [
    ("chave_invalida", "Chave de acesso inválida (≠44 díg.)"),
    ("total_inconsistente", "Valor total ≠ produtos+frete−desconto"),
    ("json_imposto_invalido", "JSON de impostos malformado"),
    ("soma_impostos_divergente", "Σ impostos detalhados ≠ valor_total_impostos"),
    ("aliquota_x_valor", "Alíquota×base ≠ valor declarado do imposto"),
    ("imposto_maior_que_nota", "Imposto > valor da nota"),
    ("simples_sem_das", "Simples Nacional SEM imposto unificado"),
    ("simples_com_extra", "Simples Nacional COM impostos avulsos extras"),
    ("regime_normal_com_simples", "Lucro Real/Presumido com SIMPLES_NACIONAL"),
    ("tipo_modelo_divergente", "Tipo do documento ≠ modelo fiscal"),
    ("nfse_com_icms", "NFSe (serviço) tributada com ICMS"),
    ("mercadoria_com_iss", "NFe/NFCe (mercadoria) tributada com ISS"),
    ("cfop_uf_interestadual", "CFOP interno (5xxx) em operação interestadual"),
    ("cfop_uf_interno", "CFOP interestadual (6xxx) em operação interna"),
    ("devolucao_cfop_saida", "Devolução com CFOP de saída"),
    ("status_invalido_com_imposto", "Nota Cancelada/Rejeitada/Denegada com imposto"),
    ("consolidada_sem_data", "Consolidada=True sem data_consolidacao"),
    ("status_consol_flag_off", "status=Consolidada mas flag desligada"),
    ("valor_negativo", "Valor negativo"),
]
total_irreg = 0
for key, label in ordem:
    n = len(findings[key])
    total_irreg += n
    flag = "OK " if n == 0 else "!! "
    print(f"{flag}{label:.<52} {n:>3}")
print("-"*70)
print(f"TOTAL DE OCORRÊNCIAS DE IRREGULARIDADE: {total_irreg}")

# Registros unicos com pelo menos 1 achado
ids_irreg = set()
for key, _ in ordem:
    for rid, _ in findings[key]:
        ids_irreg.add(rid)
print(f"NOTAS COM ≥1 IRREGULARIDADE: {len(ids_irreg)} de {N} ({100*len(ids_irreg)/N:.0f}%)")

# Salvar detalhes
with open(r"C:\Dropbox\UP\PROJECTs\_active\dev\n2bigdata\brazilian_tax_agent\data\sample\achados_detalhe.txt", "w", encoding="utf-8") as f:
    for key, label in ordem:
        if findings[key]:
            f.write(f"\n### {label} ({len(findings[key])})\n")
            for rid, desc in findings[key]:
                f.write(f"  NF id={rid}: {desc}\n")
print("\n[detalhes salvos em achados_detalhe.txt]")
