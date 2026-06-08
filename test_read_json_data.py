import json
import pandas as pd

class TaxAgentDataLoader:
    
    def load_schema(self):
        """LLM entende a estrutura primeiro"""
        with open('nfes_schema.json') as f:
            return json.load(f)
    
    def load_sample(self, n=10):
        """Envia amostra para contexto do LLM"""
        records = []
        with open('nfes_raw.jsonl') as f:
            for i, line in enumerate(f):
                if i >= n: break
                records.append(json.loads(line))
        return records
    
    def load_filtered(self, status=None, regime=None):
        """Filtra antes de enviar ao LLM (economiza tokens)"""
        df = pd.read_csv('nfes_summary.csv')
        if status:
            df = df[df['status'] == status]
        if regime:
            df = df[df['emitente_regime'] == regime]
        return df.to_json(orient='records')

# Uso com o agente
loader = TaxAgentDataLoader()

prompt = f"""
Schema da base de dados:
{loader.load_schema()}

Amostra de registros:
{loader.load_sample(n=5)}

Pergunta: Qual o total de ICMS pago por empresas do Lucro Real?
"""