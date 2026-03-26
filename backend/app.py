"""
app.py - Backend Flask do CardioIA
Fase 5 - Assistente Cardiológico Conversacional

Este arquivo implementa o servidor Flask que integra o Watson Assistant
(simulado) e expõe a API de comunicação com o frontend.

Uso:
    pip install -r requirements.txt
    python app.py
"""

import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from watson_mock import watson_assistant

# ─────────────────────────────────────────────
# CONFIGURAÇÃO DO APP
# ─────────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Permite requisições cross-origin do frontend

# Histórico de conversas em memória (substituível por banco de dados)
conversation_history: dict[str, list] = {}


# ─────────────────────────────────────────────
# ROTAS
# ─────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    """Endpoint de verificação — confirma que o backend está rodando."""
    return jsonify({
        "status": "online",
        "service": "CardioIA Backend",
        "version": "1.0.0",
        "description": "Assistente Cardiológico Conversacional - Fase 5"
    })


@app.route("/api/session", methods=["POST"])
def create_session():
    """
    Cria uma nova sessão de conversa.
    Retorna um session_id único para o cliente.
    """
    session_id = str(uuid.uuid4())
    conversation_history[session_id] = []

    return jsonify({
        "session_id": session_id,
        "message": "Sessão criada com sucesso."
    }), 201


@app.route("/api/message", methods=["POST"])
def send_message():
    """
    Processa uma mensagem do usuário e retorna a resposta do assistente.

    Body (JSON):
        {
            "session_id": "uuid-da-sessao",
            "message": "texto do usuário"
        }

    Response (JSON):
        {
            "response": "resposta do assistente",
            "intent": "intent detectado",
            "confidence": 0.9,
            "entities": [...],
            "session_id": "uuid-da-sessao"
        }
    """
    data = request.get_json()

    # Validação dos dados de entrada
    if not data:
        return jsonify({"error": "Corpo da requisição inválido."}), 400

    session_id = data.get("session_id")
    user_message = data.get("message", "").strip()

    if not session_id:
        return jsonify({"error": "session_id é obrigatório."}), 400

    if not user_message:
        return jsonify({"error": "Mensagem não pode estar vazia."}), 400

    # Inicializa histórico da sessão se não existir
    if session_id not in conversation_history:
        conversation_history[session_id] = []

    # ── Chama o Watson Assistant (simulado) ──
    watson_response = watson_assistant.message(
        session_id=session_id,
        user_text=user_message
    )

    # Extrai dados da resposta
    response_text = watson_response["output"]["generic"][0]["text"]
    intent = watson_response["intents"][0]["intent"] if watson_response["intents"] else "fallback"
    confidence = watson_response["intents"][0]["confidence"] if watson_response["intents"] else 0.0
    entities = watson_response.get("entities", [])

    # Salva no histórico
    conversation_history[session_id].append({
        "role": "user",
        "content": user_message
    })
    conversation_history[session_id].append({
        "role": "assistant",
        "content": response_text,
        "intent": intent
    })

    return jsonify({
        "response": response_text,
        "intent": intent,
        "confidence": confidence,
        "entities": entities,
        "session_id": session_id
    })


@app.route("/api/history/<session_id>", methods=["GET"])
def get_history(session_id: str):
    """
    Retorna o histórico de mensagens de uma sessão.
    """
    history = conversation_history.get(session_id, [])
    return jsonify({
        "session_id": session_id,
        "history": history,
        "total_messages": len(history)
    })


@app.route("/api/health", methods=["GET"])
def health_check():
    """Endpoint de health check para monitoramento."""
    return jsonify({
        "status": "healthy",
        "watson_mock": "active",
        "active_sessions": len(conversation_history)
    })


# ─────────────────────────────────────────────
# ENTRADA PRINCIPAL
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  CardioIA - Assistente Cardiológico")
    print("  Backend Flask + Watson Assistant Mock")
    print("=" * 50)
    print("Servidor rodando em: http://localhost:5000")
    print("Documentação da API:")
    print("  POST /api/session    - Criar sessão")
    print("  POST /api/message    - Enviar mensagem")
    print("  GET  /api/history/<id> - Ver histórico")
    print("  GET  /api/health     - Status do servidor")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5000)
