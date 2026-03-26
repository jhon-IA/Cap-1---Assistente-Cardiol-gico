"""
watson_mock.py - Simulação do IBM Watson Assistant para CardioIA
Fase 5 - Assistente Cardiológico Conversacional

Este módulo simula o comportamento do Watson Assistant localmente,
implementando intents, entities e dialog flow sem necessidade de credenciais reais.
"""

import re
from typing import Optional

# ─────────────────────────────────────────────
# INTENTS (intenções do usuário)
# ─────────────────────────────────────────────
INTENTS = {
    "saudacao": [
        "oi", "olá", "ola", "bom dia", "boa tarde", "boa noite",
        "hey", "ei", "hello", "tudo bem", "e aí", "como vai"
    ],
    "emergencia": [
        "dor no peito", "infarto", "falta de ar", "não consigo respirar",
        "nao consigo respirar", "desmaiando", "taquicardia severa", "socorro",
        "emergência", "emergencia", "coração acelerado demais", "aperto no peito"
    ],
    "sintomas": [
        "sintoma", "sinto", "dor", "pressão", "pressao", "palpitação", "palpitacao",
        "tontura", "cansaço", "cansaco", "falta de ar", "inchaço", "inchaco",
        "batimento", "coração", "coracao", "irregular", "arritmia", "bradicardia",
        "taquicardia", "sudorese", "suor frio"
    ],
    "medicamentos": [
        "medicamento", "remédio", "remedio", "medicina", "dose", "comprimido",
        "aspirina", "metoprolol", "losartana", "atenolol", "captopril",
        "ramipril", "amlodipina", "furosemida", "digoxina", "warfarina",
        "tomar", "medicação", "medicacao", "posologia"
    ],
    "agendamento": [
        "consulta", "agendar", "marcar", "horário", "horario", "médico",
        "medico", "cardiologista", "appointment", "disponível", "disponivel",
        "próxima consulta", "próximo horário"
    ],
    "resultados": [
        "resultado", "exame", "ecg", "eletrocardiograma", "eco", "ecocardiograma",
        "holter", "mapa", "pressão arterial", "frequência cardíaca", "laudo",
        "relatório", "relatório médico"
    ],
    "orientacoes": [
        "dieta", "alimentação", "alimentacao", "exercício", "exercicio",
        "atividade física", "atividade fisica", "estilo de vida", "dica",
        "hábito", "habito", "prevenção", "prevencao", "cuidado"
    ],
    "despedida": [
        "tchau", "bye", "obrigado", "obrigada", "até mais", "ate mais",
        "até logo", "ate logo", "adeus", "encerrar", "finalizar"
    ],
    "ajuda": [
        "ajuda", "help", "não sei", "nao sei", "como funciona", "o que pode",
        "o que você faz", "o que voce faz", "capacidades", "menu"
    ]
}

# ─────────────────────────────────────────────
# ENTITIES (entidades extraídas da mensagem)
# ─────────────────────────────────────────────
ENTITIES = {
    "sintomas_cardiacos": [
        "dor no peito", "pressão alta", "palpitação", "taquicardia",
        "bradicardia", "arritmia", "tontura", "falta de ar",
        "inchaço nos pés", "cansaço excessivo", "suor frio"
    ],
    "medicamentos_comuns": [
        "aspirina", "metoprolol", "losartana", "atenolol", "captopril",
        "ramipril", "amlodipina", "furosemida", "digoxina", "warfarina",
        "clopidogrel", "atorvastatina", "sinvastatina"
    ],
    "urgencia_alta": [
        "dor no peito", "infarto", "falta de ar severa", "desmaio",
        "taquicardia severa", "parada cardíaca"
    ]
}

# ─────────────────────────────────────────────
# RESPOSTAS POR INTENT (dialog nodes)
# ─────────────────────────────────────────────
RESPONSES = {
    "saudacao": [
        "Olá! Sou o CardioIA, seu assistente cardiológico virtual. 💙\n"
        "Estou aqui para ajudá-lo com informações sobre saúde cardiovascular.\n\n"
        "Posso ajudá-lo com:\n"
        "• Orientações sobre sintomas cardíacos\n"
        "• Informações sobre medicamentos\n"
        "• Agendamento de consultas\n"
        "• Interpretação de exames\n"
        "• Hábitos saudáveis para o coração\n\n"
        "⚠️ *Importante: Sou um assistente informativo. Em emergências, ligue imediatamente para o SAMU (192).*\n\n"
        "Como posso ajudá-lo hoje?"
    ],
    "emergencia": [
        "🚨 *ATENÇÃO - POSSÍVEL EMERGÊNCIA CARDÍACA!*\n\n"
        "Os sintomas que você descreveu podem indicar uma emergência.\n\n"
        "**LIGUE AGORA:**\n"
        "• 🆘 SAMU: **192**\n"
        "• 🚒 Bombeiros: **193**\n"
        "• 🚑 Emergência: **192**\n\n"
        "Enquanto aguarda socorro:\n"
        "1. Sente-se ou deite-se em posição confortável\n"
        "2. Desaperte roupas apertadas\n"
        "3. Se consciente, mastigue 1 comprimido de AAS 100mg (se disponível)\n"
        "4. Não dirija sozinho ao hospital\n\n"
        "Alguém está com você agora?"
    ],
    "sintomas": [
        "Entendo que você está preocupado com seus sintomas. Vou ajudá-lo.\n\n"
        "Para melhor orientá-lo, me diga:\n"
        "1. Há quanto tempo você está sentindo esses sintomas?\n"
        "2. A intensidade é leve, moderada ou forte?\n"
        "3. Os sintomas aparecem em repouso ou durante atividade?\n\n"
        "⚠️ *Lembre-se: apenas um cardiologista pode fazer um diagnóstico preciso.*\n"
        "Caso os sintomas sejam intensos ou súbitos, procure atendimento de urgência imediatamente."
    ],
    "medicamentos": [
        "Posso fornecer informações gerais sobre medicamentos cardiovasculares.\n\n"
        "⚠️ *Importante:* Nunca altere sua medicação sem orientação médica.\n\n"
        "Medicamentos cardiovasculares comuns incluem:\n"
        "• **Betabloqueadores** (Metoprolol, Atenolol): controlam frequência cardíaca\n"
        "• **IECA** (Captopril, Ramipril): reduzem pressão arterial\n"
        "• **BRA** (Losartana): tratam hipertensão\n"
        "• **Anticoagulantes** (Warfarina, Clopidogrel): previnem coágulos\n"
        "• **Estatinas** (Atorvastatina): controlam colesterol\n\n"
        "Sobre qual medicamento específico você gostaria de saber mais?"
    ],
    "agendamento": [
        "Vou ajudá-lo com o agendamento de consulta cardiológica.\n\n"
        "📅 Para agendar uma consulta, você pode:\n\n"
        "**Pelo plano de saúde:**\n"
        "• Acesse o portal ou app do seu plano\n"
        "• Ligue para a central de agendamentos\n\n"
        "**Pelo SUS:**\n"
        "• Procure a UBS (Unidade Básica de Saúde) mais próxima\n"
        "• Solicite encaminhamento ao cardiologista\n\n"
        "**Clínicas particulares:**\n"
        "• Disponibilidade geralmente mais rápida\n\n"
        "Você tem plano de saúde ou prefere atendimento pelo SUS?"
    ],
    "resultados": [
        "Posso ajudá-lo a entender seus exames cardiológicos.\n\n"
        "Exames cardíacos mais comuns:\n"
        "• **ECG (Eletrocardiograma)**: registra atividade elétrica do coração\n"
        "• **Ecocardiograma**: imagem ultrassonográfica do coração\n"
        "• **Holter**: monitoramento cardíaco por 24-48h\n"
        "• **MAPA**: monitoramento ambulatorial da pressão arterial\n"
        "• **Teste Ergométrico**: avalia coração durante esforço\n\n"
        "Qual exame você gostaria de entender melhor?\n\n"
        "⚠️ *A interpretação final dos resultados deve ser feita pelo seu médico.*"
    ],
    "orientacoes": [
        "Ótimo! Cuidar do coração começa nos hábitos diários. 💚\n\n"
        "**Alimentação Saudável:**\n"
        "• Reduza sal, açúcar e gorduras saturadas\n"
        "• Prefira frutas, verduras e grãos integrais\n"
        "• Consuma peixes ricos em ômega-3 (salmão, sardinha)\n\n"
        "**Atividade Física:**\n"
        "• Mínimo de 150 min/semana de atividade moderada\n"
        "• Caminhada, natação ou ciclismo são excelentes opções\n"
        "• Consulte seu médico antes de iniciar\n\n"
        "**Outros hábitos:**\n"
        "• Não fumar — principal fator de risco cardiovascular\n"
        "• Controle o estresse (meditação, yoga)\n"
        "• Durma bem (7-8 horas por noite)\n"
        "• Monitorize pressão e glicemia regularmente\n\n"
        "Gostaria de mais detalhes sobre algum ponto?"
    ],
    "despedida": [
        "Foi um prazer ajudá-lo! 💙\n\n"
        "Lembre-se:\n"
        "• Mantenha consultas regulares com seu cardiologista\n"
        "• Em emergências: SAMU 192\n"
        "• Cuide do seu coração todos os dias!\n\n"
        "Até logo e cuide-se! 🫀"
    ],
    "ajuda": [
        "Olá! Sou o CardioIA e posso ajudá-lo com:\n\n"
        "1. 🩺 **Sintomas cardíacos** — orientações iniciais sobre o que você está sentindo\n"
        "2. 💊 **Medicamentos** — informações sobre medicamentos cardiovasculares\n"
        "3. 📅 **Agendamento** — como marcar consultas cardiológicas\n"
        "4. 📋 **Exames** — o que significam seus resultados\n"
        "5. 🌱 **Estilo de vida** — dicas para um coração saudável\n"
        "6. 🚨 **Emergências** — o que fazer em situações de urgência\n\n"
        "Basta me contar o que você precisa!"
    ],
    "fallback": [
        "Desculpe, não entendi completamente sua mensagem. 🤔\n\n"
        "Posso ajudá-lo com:\n"
        "• Sintomas cardíacos\n"
        "• Medicamentos cardiovasculares\n"
        "• Agendamento de consultas\n"
        "• Interpretação de exames\n"
        "• Hábitos saudáveis\n\n"
        "Poderia reformular sua pergunta ou escolher um dos tópicos acima?\n\n"
        "⚠️ *Em caso de emergência, ligue 192 (SAMU).*"
    ]
}


class WatsonMock:
    """
    Simulação do IBM Watson Assistant.
    Implementa detecção de intents, extração de entities e geração de respostas.
    """

    def __init__(self):
        self.session_context = {}

    def classify_intent(self, text: str) -> tuple[str, float]:
        """
        Classifica a intenção do usuário com base em palavras-chave.
        Retorna (intent, confidence).
        """
        text_lower = text.lower().strip()

        # Verifica emergência com prioridade máxima
        for keyword in INTENTS["emergencia"]:
            if keyword in text_lower:
                return "emergencia", 0.98

        scores = {}
        for intent, keywords in INTENTS.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            if score > 0:
                scores[intent] = score / len(keywords)

        if not scores:
            return "fallback", 0.0

        best_intent = max(scores, key=scores.get)
        confidence = min(scores[best_intent] * 10, 1.0)
        return best_intent, round(confidence, 2)

    def extract_entities(self, text: str) -> list[dict]:
        """
        Extrai entidades do texto do usuário.
        Retorna lista de entidades encontradas.
        """
        text_lower = text.lower()
        found = []

        for entity_type, values in ENTITIES.items():
            for value in values:
                if value in text_lower:
                    found.append({
                        "entity": entity_type,
                        "value": value,
                        "confidence": 0.9
                    })
        return found

    def get_response(self, intent: str) -> str:
        """Retorna a resposta adequada para o intent detectado."""
        responses = RESPONSES.get(intent, RESPONSES["fallback"])
        return responses[0]  # Pode ser expandido para múltiplas respostas

    def message(self, session_id: str, user_text: str) -> dict:
        """
        Processa uma mensagem do usuário e retorna a resposta do assistente.
        Simula a API do Watson Assistant.
        """
        intent, confidence = self.classify_intent(user_text)
        entities = self.extract_entities(user_text)
        response_text = self.get_response(intent)

        # Atualiza contexto da sessão
        self.session_context[session_id] = {
            "last_intent": intent,
            "last_entities": entities
        }

        return {
            "output": {
                "generic": [
                    {
                        "response_type": "text",
                        "text": response_text
                    }
                ]
            },
            "intents": [
                {
                    "intent": intent,
                    "confidence": confidence
                }
            ],
            "entities": entities,
            "context": {
                "global": {
                    "session_id": session_id
                }
            }
        }


# Instância global do mock
watson_assistant = WatsonMock()
