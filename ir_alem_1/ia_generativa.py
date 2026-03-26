"""
ia_generativa.py — IR ALÉM 1: IA Generativa e Extração de Informações Clínicas
CardioIA Fase 5

Objetivo: Demonstrar como técnicas de prompting e IA Generativa podem ser usadas
para extrair informações estruturadas de textos clínicos não estruturados,
simulando a integração com um LLM (Large Language Model).

Este script implementa:
1. Pipeline de extração de entidades clínicas via prompting
2. Estruturação da saída em formato JSON
3. Simulação de diferentes tipos de textos clínicos

Uso:
    pip install openai python-dotenv  # (para uso com API real)
    python ia_generativa.py
"""

import json
import re
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DO MODELO
# Para uso com API real (OpenAI/IBM Watson NLU), descomente e configure:
#
# from openai import OpenAI
# client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
#
# def call_llm(prompt: str) -> str:
#     response = client.chat.completions.create(
#         model="gpt-4o",
#         messages=[{"role": "user", "content": prompt}]
#     )
#     return response.choices[0].message.content
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────
# SIMULAÇÃO DO LLM (modo offline — sem API key)
# ─────────────────────────────────────────────────────────────────────────────

def simulated_llm(prompt: str, context_text: str) -> str:
    """
    Simula a resposta de um LLM para extração de informações clínicas.
    Em produção, substitua por chamada real à API do modelo.
    """
    text_lower = context_text.lower()

    # ── Detecção de entidades clínicas ────────────────────────────────────────
    paciente = re.search(
        r"paciente[:\s]+([A-Z][a-z]+ [A-Z][a-z]+)", context_text
    )
    idade = re.search(r"(\d+)\s*anos", context_text)
    sexo = "Masculino" if any(w in text_lower for w in ["masculino", "senhor", " sr.", "homem"]) \
           else "Feminino" if any(w in text_lower for w in ["feminino", "senhora", "sra.", "mulher"]) \
           else "Não informado"

    # Sintomas
    sintomas_dict = {
        "dor no peito": ["dor no peito", "dor torácica", "angina", "aperto no peito"],
        "dispneia": ["falta de ar", "dispneia", "dificuldade para respirar", "cansaço"],
        "palpitações": ["palpitação", "taquicardia", "batimentos acelerados"],
        "edema": ["inchaço", "edema", "inchação"],
        "tontura": ["tontura", "vertigem", "síncope", "desmaio"],
        "bradicardia": ["bradicardia", "frequência baixa", "pulso lento"],
    }
    sintomas_encontrados = [s for s, kws in sintomas_dict.items()
                            if any(k in text_lower for k in kws)]

    # Diagnósticos
    diag_dict = {
        "Insuficiência Cardíaca": ["insuficiência cardíaca", "ic ", "icfe", "icc"],
        "Hipertensão Arterial": ["hipertensão", "pressão alta", "has "],
        "Fibrilação Atrial": ["fibrilação atrial", "fa ", "arritmia"],
        "Infarto Agudo do Miocárdio": ["infarto", "iam ", "síndrome coronária"],
        "Angina": ["angina", "insuficiência coronária"],
    }
    diagnosticos = [d for d, kws in diag_dict.items()
                    if any(k in text_lower for k in kws)]

    # Medicamentos
    med_dict = {
        "Metoprolol": ["metoprolol"],
        "Losartana": ["losartana"],
        "Enalapril": ["enalapril"],
        "Furosemida": ["furosemida"],
        "Aspirina": ["aspirina", "ácido acetilsalicílico", "aas"],
        "Warfarina": ["warfarina"],
        "Atorvastatina": ["atorvastatina", "sinvastatina"],
        "Clopidogrel": ["clopidogrel"],
        "Carvedilol": ["carvedilol"],
        "Captopril": ["captopril"],
    }
    medicamentos = [m for m, kws in med_dict.items()
                    if any(k in text_lower for k in kws)]

    # Exames
    exames_dict = {
        "ECG": ["ecg", "eletrocardiograma"],
        "Ecocardiograma": ["eco", "ecocardiograma"],
        "Holter": ["holter"],
        "MAPA": ["mapa"],
        "Hemograma": ["hemograma", "sangue"],
        "Troponina": ["troponina"],
        "BNP / NT-proBNP": ["bnp", "nt-probnp", "probnp"],
    }
    exames = [e for e, kws in exames_dict.items()
              if any(k in text_lower for k in kws)]

    # Nível de urgência
    urgencia_keywords = {
        "alta": ["emergência", "urgente", "imediato", "iam", "infarto", "parada"],
        "média": ["consulta urgente", "48h", "72h", "breve"],
        "baixa": ["acompanhamento", "rotina", "monitoramento", "retorno"],
    }
    nivel_urgencia = "baixa"
    for nivel, kws in urgencia_keywords.items():
        if any(k in text_lower for k in kws):
            nivel_urgencia = nivel
            break

    # Monta JSON estruturado
    resultado = {
        "extracao_realizada_em": datetime.now().isoformat(),
        "modelo_utilizado": "LLM Simulado (CardioIA v1.0)",
        "paciente": {
            "nome": paciente.group(1) if paciente else "Não identificado",
            "idade": int(idade.group(1)) if idade else None,
            "sexo": sexo,
        },
        "informacoes_clinicas": {
            "sintomas_identificados": sintomas_encontrados,
            "hipoteses_diagnosticas": diagnosticos,
            "medicamentos_mencionados": medicamentos,
            "exames_solicitados_ou_realizados": exames,
        },
        "avaliacao_risco": {
            "nivel_urgencia": nivel_urgencia,
            "requer_encaminhamento_emergencia": nivel_urgencia == "alta",
            "requer_consulta_cardiologista": len(sintomas_encontrados) > 0 or len(diagnosticos) > 0,
        },
        "qualidade_extracao": {
            "entidades_encontradas": (
                len(sintomas_encontrados) + len(diagnosticos) +
                len(medicamentos) + len(exames)
            ),
            "confianca_estimada": 0.82 if len(sintomas_encontrados) > 1 else 0.65,
        },
    }
    return json.dumps(resultado, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATES DE PROMPT (técnicas de prompting)
# ─────────────────────────────────────────────────────────────────────────────

def build_extraction_prompt(clinical_text: str) -> str:
    """
    Constrói prompt para extração de entidades clínicas usando
    a técnica de Few-Shot Prompting com Chain-of-Thought.
    """
    return f"""Você é um sistema especializado em extração de informações clínicas cardiológicas.

## TAREFA
Analise o texto clínico abaixo e extraia as informações estruturadas no formato JSON especificado.

## EXEMPLO (Few-Shot)
Texto: "Paciente João Silva, 65 anos, com dor no peito e falta de ar. ECG evidenciou FA. Iniciado Metoprolol."
Saída:
{{
  "paciente": {{"nome": "João Silva", "idade": 65}},
  "sintomas": ["dor no peito", "falta de ar"],
  "diagnosticos": ["Fibrilação Atrial"],
  "medicamentos": ["Metoprolol"],
  "exames": ["ECG"],
  "urgencia": "alta"
}}

## RACIOCÍNIO (Chain-of-Thought)
1. Identifique dados demográficos do paciente
2. Liste todos os sintomas cardiovasculares mencionados
3. Identifique hipóteses diagnósticas ou diagnósticos confirmados
4. Liste medicamentos prescritos ou mencionados
5. Identifique exames realizados ou solicitados
6. Avalie o nível de urgência com base no contexto clínico

## TEXTO A ANALISAR
{clinical_text}

## RESPOSTA (JSON estruturado):
"""


def extract_clinical_info(clinical_text: str) -> dict:
    """
    Pipeline principal de extração de informações clínicas.

    Em produção:
    1. Pré-processamento do texto
    2. Envio ao LLM com prompt estruturado
    3. Pós-processamento e validação da saída
    4. Armazenamento em formato estruturado
    """
    # Etapa 1: Pré-processamento
    cleaned_text = clinical_text.strip()
    cleaned_text = re.sub(r"\s+", " ", cleaned_text)

    # Etapa 2: Construção do prompt
    prompt = build_extraction_prompt(cleaned_text)

    # Etapa 3: Chamada ao modelo (simulada)
    raw_response = simulated_llm(prompt, cleaned_text)

    # Etapa 4: Parsing da resposta
    try:
        extracted = json.loads(raw_response)
    except json.JSONDecodeError:
        extracted = {"erro": "Falha no parsing da resposta do modelo", "raw": raw_response}

    # Etapa 5: Enriquecimento com metadados
    extracted["_metadados"] = {
        "texto_original_tamanho": len(clinical_text),
        "prompt_tokens_estimados": len(prompt.split()),
        "pipeline_versao": "1.0.0",
    }

    return extracted


# ─────────────────────────────────────────────────────────────────────────────
# CASOS DE TESTE
# ─────────────────────────────────────────────────────────────────────────────

CLINICAL_CASES = [
    {
        "id": "CASO_001",
        "descricao": "Paciente com insuficiência cardíaca",
        "texto": """
        Paciente Maria Santos, 72 anos, sexo feminino, comparece ao pronto-atendimento
        com queixa de intensa falta de ar há 3 dias, inchaço nos pés e cansaço progressivo.
        Hipertensa há 15 anos, em uso de Losartana 50mg e Furosemida 40mg.
        Ao exame: PA 160/95 mmHg, FC 98 bpm, saturação 89%.
        ECG mostra taquicardia sinusal. Ecocardiograma anterior com FE 35%.
        Hipótese diagnóstica: Insuficiência Cardíaca descompensada.
        Solicitado BNP, hemograma e troponina. Internação indicada.
        """,
    },
    {
        "id": "CASO_002",
        "descricao": "Paciente com dor torácica aguda",
        "texto": """
        Paciente Carlos Oliveira, 58 anos, masculino, refere dor no peito intensa com
        irradiação para o braço esquerdo há 45 minutos, associada a sudorese fria e náusea.
        Sem histórico cardíaco prévio. Tabagista há 30 anos. PA 140/90, FC 110 bpm.
        ECG: supradesnivelamento de ST em D2, D3, aVF — compatível com IAM inferior.
        Conduta emergencial: AAS 300mg mastigado, Clopidogrel, Heparina.
        Acionada equipe de hemodinâmica. Emergência — transferência imediata indicada.
        """,
    },
    {
        "id": "CASO_003",
        "descricao": "Consulta de rotina — hipertensão controlada",
        "texto": """
        Retorno de Fernanda Costa, 45 anos, em acompanhamento de hipertensão arterial.
        Paciente refere boa adesão ao Atenolol 50mg e Captopril 25mg. Sem sintomas.
        PA hoje: 128/82 mmHg, FC 68 bpm. Sem edema, sem tontura.
        Holter realizado há 1 mês sem arritmias significativas.
        MAPA com bom controle pressórico. Atorvastatina 20mg para dislipidemia leve.
        Conduta: manter medicação atual, retorno em 3 meses. Orientada sobre dieta e exercícios.
        """,
    },
]


# ─────────────────────────────────────────────────────────────────────────────
# EXECUÇÃO PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("  CardioIA — IR ALÉM 1: IA Generativa e Extração Clínica")
    print("  Técnica: Few-Shot Prompting + Chain-of-Thought")
    print("=" * 70)

    all_results = []

    for case in CLINICAL_CASES:
        print(f"\n{'─'*60}")
        print(f"📋 Processando: {case['id']} — {case['descricao']}")
        print(f"{'─'*60}")

        result = extract_clinical_info(case["texto"])
        result["caso_id"] = case["id"]
        result["descricao_caso"] = case["descricao"]

        all_results.append(result)

        # Exibe resumo
        info = result.get("informacoes_clinicas", {})
        pac  = result.get("paciente", {})
        risco = result.get("avaliacao_risco", {})

        print(f"  👤 Paciente: {pac.get('nome','—')} | {pac.get('idade','—')} anos | {pac.get('sexo','—')}")
        print(f"  🩺 Sintomas: {', '.join(info.get('sintomas_identificados', ['nenhum'])) or 'nenhum'}")
        print(f"  🏥 Diagnósticos: {', '.join(info.get('hipoteses_diagnosticas', ['—'])) or '—'}")
        print(f"  💊 Medicamentos: {', '.join(info.get('medicamentos_mencionados', ['—'])) or '—'}")
        print(f"  🔬 Exames: {', '.join(info.get('exames_solicitados_ou_realizados', ['—'])) or '—'}")
        print(f"  ⚠️  Urgência: {risco.get('nivel_urgencia','—').upper()}")

    # Salva resultados
    output_file = "resultados_extracao.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*70}")
    print(f"✅ Processados {len(CLINICAL_CASES)} casos clínicos.")
    print(f"📁 Resultados salvos em: {output_file}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
