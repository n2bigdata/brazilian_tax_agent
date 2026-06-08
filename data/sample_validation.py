# Ler e validar o JSONL
print("\n🔍 Validando JSONL...")
with open('.\\sample\\nfes_amostra.jsonl', 'r', encoding='utf-8') as f:
    linhas = f.readlines()
    print(f"Total de linhas: {len(linhas)}")
    print(f"\nPrimeiro registro:")
    print(json.dumps(json.loads(linhas[0]), indent=2, ensure_ascii=False)[:500])