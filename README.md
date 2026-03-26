# CardioIA — Fase 5: Assistente Cardiológico Conversacional

Projeto interdisciplinar — Processamento de Linguagem Natural / Chatbots & Virtual Agents

---

## Estrutura do Projeto

```
cardioIA/
├── backend/
│   ├── app.py                  # Servidor Flask (API REST)
│   ├── watson_mock.py          # Simulação do Watson Assistant
│   ├── watson_config.json      # Configuração de intents/entities/dialog
│   ├── requirements.txt        # Dependências Python
│   └── relatorio_parte1.pdf    # Relatório técnico — Parte 1
├── frontend/
│   └── index.html              # Interface de chat (HTML/CSS/JS)
├── ir_alem_1/
│   ├── ia_generativa.py        # Extração clínica com IA Generativa
│   └── explicacao_fluxo_ia_generativa.pdf
├── ir_alem_2/
│   ├── automacao_rpa.py        # Robô RPA de monitoramento
│   ├── schema_relacional.sql   # Schema do banco SQLite
│   └── relatorio_tecnico_rpa.pdf
└── README.md
```

---

## Como Executar

### Pré-requisitos
```bash
python 3.10+
pip install flask flask-cors
```

### 1. Iniciar o backend
```bash
cd backend
pip install -r requirements.txt
python app.py
# Servidor em: http://localhost:5000
```

### 2. Abrir o frontend
Abra `frontend/index.html` diretamente no navegador.

### 3. IR ALÉM 1 — IA Generativa
```bash
cd ir_alem_1
python ia_generativa.py
```

### 4. IR ALÉM 2 — Automação RPA
```bash
cd ir_alem_2
python automacao_rpa.py
```

---

## API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Status do servidor |
| POST | `/api/session` | Criar nova sessão |
| POST | `/api/message` | Enviar mensagem |
| GET | `/api/history/<id>` | Histórico da sessão |
| GET | `/api/health` | Health check |

---

## Intents Suportados

`saudacao` · `emergencia` · `sintomas` · `medicamentos` · `agendamento` · `resultados` · `orientacoes` · `despedida` · `ajuda`

---

⚠️ **Aviso:** Este assistente é informativo e não substitui consulta médica. Em emergências, ligue **192 (SAMU)**.
