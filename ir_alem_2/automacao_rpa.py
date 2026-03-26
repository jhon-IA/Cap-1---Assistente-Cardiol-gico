"""
automacao_rpa.py — IR ALÉM 2: Automação Inteligente com RPA, IA e Dados Híbridos
CardioIA Fase 5

Objetivo: Simular um robô de monitoramento clínico que:
1. Lê periodicamente dados clínicos de um banco RELACIONAL (SQLite)
2. Aplica regras de IA para detectar anomalias/padrões de risco
3. Registra logs e metadados em banco NÃO RELACIONAL (JSON — simula MongoDB)
4. Gera alertas rastreáveis com metadados completos

Arquitetura:
    SQLite  ──► Robô RPA ──► Análise de IA ──► Alertas
                    │
                    └──► JSON/MongoDB ──► Logs de execução

Uso:
    pip install sqlite3 (já incluso no Python)
    python automacao_rpa.py
"""

import sqlite3
import json
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO
# ─────────────────────────────────────────────────────────────────────────────
DB_PATH     = "cardio_relacional.db"
LOG_PATH    = "logs_execucao.json"     # Simula coleção MongoDB
ALERTA_PATH = "alertas_nao_rel.json"  # Simula coleção MongoDB de alertas

# ── Limiares clínicos (baseados em diretrizes cardiológicas) ─────────────────
LIMIARES = {
    "pressao_sistolica":   {"normal": 120, "elevada": 130, "critica": 180},
    "pressao_diastolica":  {"normal": 80,  "elevada": 90,  "critica": 120},
    "frequencia_cardiaca": {"min": 50,     "max": 100,     "critica_max": 150},
    "saturacao_o2":        {"normal": 95,  "alerta": 90,   "critica": 85},
    "glicemia":            {"normal": 100, "alerta": 126,  "critica": 300},
}

ADESAO_MINIMA_PORCENTAGEM = 70  # % mínimo de adesão ao tratamento


# ─────────────────────────────────────────────────────────────────────────────
# BANCO NÃO RELACIONAL (simulação JSON / MongoDB)
# ─────────────────────────────────────────────────────────────────────────────

class JSONDatabase:
    """Simula coleções MongoDB usando arquivos JSON locais."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self._ensure_file()

    def _ensure_file(self):
        if not Path(self.filepath).exists():
            with open(self.filepath, "w") as f:
                json.dump([], f)

    def insert(self, document: dict) -> str:
        """Insere um documento e retorna o _id gerado."""
        doc_id = str(uuid.uuid4())
        document["_id"] = doc_id
        document["_created_at"] = datetime.now().isoformat()

        docs = self._load()
        docs.append(document)
        self._save(docs)
        return doc_id

    def find(self, filter_fn=None) -> list:
        """Retorna documentos, opcionalmente filtrados."""
        docs = self._load()
        if filter_fn:
            return [d for d in docs if filter_fn(d)]
        return docs

    def count(self) -> int:
        return len(self._load())

    def _load(self) -> list:
        with open(self.filepath, "r") as f:
            return json.load(f)

    def _save(self, data: list):
        with open(self.filepath, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# BANCO RELACIONAL (SQLite)
# ─────────────────────────────────────────────────────────────────────────────

def init_db(db_path: str) -> sqlite3.Connection:
    """Inicializa o banco SQLite com o schema e dados de exemplo."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    schema_file = Path(__file__).parent / "schema_relacional.sql"
    if schema_file.exists():
        with open(schema_file) as f:
            conn.executescript(f.read())
    else:
        # Schema mínimo inline caso o arquivo não esteja disponível
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS pacientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL, cpf TEXT UNIQUE NOT NULL,
                data_nascimento DATE, sexo TEXT
            );
            CREATE TABLE IF NOT EXISTS medicoes_clinicas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paciente_id INTEGER,
                timestamp_medicao DATETIME DEFAULT CURRENT_TIMESTAMP,
                pressao_sistolica INTEGER, pressao_diastolica INTEGER,
                frequencia_cardiaca INTEGER, saturacao_o2 REAL, glicemia INTEGER
            );
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paciente_id INTEGER,
                timestamp_alerta DATETIME DEFAULT CURRENT_TIMESTAMP,
                tipo_alerta TEXT, nivel_gravidade TEXT, valor_medido TEXT,
                mensagem TEXT, resolvido BOOLEAN DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS adesao_tratamento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paciente_id INTEGER, data_registro DATE,
                tomou_medicacao BOOLEAN, observacao TEXT
            );
            INSERT OR IGNORE INTO pacientes (nome, cpf, data_nascimento, sexo) VALUES
                ('Maria Santos','111.222.333-01','1954-03-12','F'),
                ('Carlos Oliveira','444.555.666-02','1968-07-25','M'),
                ('Fernanda Costa','777.888.999-03','1981-11-08','F');
            INSERT OR IGNORE INTO medicoes_clinicas
                (paciente_id, pressao_sistolica, pressao_diastolica, frequencia_cardiaca, saturacao_o2, glicemia) VALUES
                (1,165,95,98,88.5,110),(1,158,92,101,89.0,108),(1,172,100,105,87.5,115),
                (2,138,88,72,97.0,95),(2,145,90,75,96.5,100),
                (3,128,82,68,98.0,90),(3,125,80,66,98.5,88);
            INSERT OR IGNORE INTO adesao_tratamento (paciente_id, data_registro, tomou_medicacao) VALUES
                (1, DATE('now','-6 days'),1),(1, DATE('now','-5 days'),1),
                (1, DATE('now','-4 days'),0),(1, DATE('now','-3 days'),1),
                (1, DATE('now','-2 days'),0),(2, DATE('now','-2 days'),1),(3, DATE('now','-1 days'),1);
        """)
    conn.commit()
    return conn


# ─────────────────────────────────────────────────────────────────────────────
# MOTOR DE ANÁLISE DE IA
# ─────────────────────────────────────────────────────────────────────────────

def analisar_medicao(medicao: dict) -> list[dict]:
    """
    Aplica regras de IA para detectar anomalias em uma medição clínica.
    Retorna lista de alertas gerados.
    """
    alertas = []
    lim = LIMIARES

    def criar_alerta(tipo, gravidade, valor, referencia, mensagem):
        return {
            "tipo_alerta": tipo,
            "nivel_gravidade": gravidade,
            "valor_medido": str(valor),
            "valor_referencia": str(referencia),
            "mensagem": mensagem,
        }

    # ── Pressão arterial sistólica ─────────────────────────────────────────
    pas = medicao.get("pressao_sistolica")
    if pas:
        if pas >= lim["pressao_sistolica"]["critica"]:
            alertas.append(criar_alerta(
                "hipertensao_critica", "critico", f"{pas} mmHg",
                f"< {lim['pressao_sistolica']['critica']} mmHg",
                f"Pressão sistólica crítica: {pas} mmHg. Risco de evento cardiovascular agudo."
            ))
        elif pas >= lim["pressao_sistolica"]["elevada"]:
            alertas.append(criar_alerta(
                "hipertensao", "alto", f"{pas} mmHg",
                f"< {lim['pressao_sistolica']['elevada']} mmHg",
                f"Pressão sistólica elevada: {pas} mmHg. Monitoramento intensivo indicado."
            ))

    # ── Frequência cardíaca ────────────────────────────────────────────────
    fc = medicao.get("frequencia_cardiaca")
    if fc:
        if fc >= lim["frequencia_cardiaca"]["critica_max"]:
            alertas.append(criar_alerta(
                "taquicardia_critica", "critico", f"{fc} bpm",
                f"< {lim['frequencia_cardiaca']['critica_max']} bpm",
                f"Taquicardia crítica: {fc} bpm. Avaliação médica imediata necessária."
            ))
        elif fc > lim["frequencia_cardiaca"]["max"]:
            alertas.append(criar_alerta(
                "taquicardia", "medio", f"{fc} bpm",
                f"≤ {lim['frequencia_cardiaca']['max']} bpm",
                f"Frequência cardíaca elevada: {fc} bpm."
            ))
        elif fc < lim["frequencia_cardiaca"]["min"]:
            alertas.append(criar_alerta(
                "bradicardia", "medio", f"{fc} bpm",
                f"≥ {lim['frequencia_cardiaca']['min']} bpm",
                f"Bradicardia detectada: {fc} bpm."
            ))

    # ── Saturação de oxigênio ──────────────────────────────────────────────
    spo2 = medicao.get("saturacao_o2")
    if spo2:
        if spo2 < lim["saturacao_o2"]["critica"]:
            alertas.append(criar_alerta(
                "hipoxia_critica", "critico", f"{spo2}%",
                f"≥ {lim['saturacao_o2']['critica']}%",
                f"Hipoxia crítica: SpO2 = {spo2}%. Suporte de oxigênio e atenção imediata necessários."
            ))
        elif spo2 < lim["saturacao_o2"]["alerta"]:
            alertas.append(criar_alerta(
                "hipoxia", "alto", f"{spo2}%",
                f"≥ {lim['saturacao_o2']['alerta']}%",
                f"Saturação de O2 baixa: {spo2}%. Avaliação respiratória indicada."
            ))

    # ── Glicemia ──────────────────────────────────────────────────────────
    gli = medicao.get("glicemia")
    if gli:
        if gli >= lim["glicemia"]["critica"]:
            alertas.append(criar_alerta(
                "hiperglicemia_critica", "critico", f"{gli} mg/dL",
                f"< {lim['glicemia']['critica']} mg/dL",
                f"Hiperglicemia crítica: {gli} mg/dL. Risco aumentado de eventos cardiovasculares."
            ))
        elif gli >= lim["glicemia"]["alerta"]:
            alertas.append(criar_alerta(
                "hiperglicemia", "medio", f"{gli} mg/dL",
                f"< {lim['glicemia']['alerta']} mg/dL",
                f"Glicemia elevada: {gli} mg/dL. Monitoramento diabético recomendado."
            ))

    return alertas


def analisar_adesao(conn: sqlite3.Connection, paciente_id: int) -> dict | None:
    """Analisa a adesão ao tratamento nos últimos 7 dias."""
    cursor = conn.execute("""
        SELECT COUNT(*) as total,
               SUM(CASE WHEN tomou_medicacao = 1 THEN 1 ELSE 0 END) as tomou
        FROM adesao_tratamento
        WHERE paciente_id = ?
          AND data_registro >= DATE('now', '-7 days')
    """, (paciente_id,))
    row = cursor.fetchone()
    if not row or row["total"] == 0:
        return None

    porcentagem = (row["tomou"] / row["total"]) * 100
    if porcentagem < ADESAO_MINIMA_PORCENTAGEM:
        return {
            "tipo_alerta": "baixa_adesao_tratamento",
            "nivel_gravidade": "medio" if porcentagem >= 50 else "alto",
            "valor_medido": f"{porcentagem:.0f}%",
            "valor_referencia": f"≥ {ADESAO_MINIMA_PORCENTAGEM}%",
            "mensagem": (
                f"Adesão ao tratamento: {porcentagem:.0f}% nos últimos 7 dias "
                f"({row['tomou']}/{row['total']} doses). "
                f"Intervenção farmacêutica/educacional recomendada."
            ),
        }
    return None


# ─────────────────────────────────────────────────────────────────────────────
# ROBÔ RPA PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────

class CardioRPA:
    """
    Robô de Processo Automatizado para monitoramento cardiológico.
    Combina banco relacional (SQLite) e não relacional (JSON/MongoDB).
    """

    def __init__(self):
        self.conn      = init_db(DB_PATH)
        self.logs_db   = JSONDatabase(LOG_PATH)
        self.alertas_db = JSONDatabase(ALERTA_PATH)
        self.run_id    = str(uuid.uuid4())[:8]
        self.timestamp = datetime.now()

    def log(self, nivel: str, mensagem: str, dados: dict = None):
        """Registra log no banco não relacional."""
        entry = {
            "run_id": self.run_id,
            "nivel": nivel,
            "mensagem": mensagem,
            "dados": dados or {},
            "componente": "CardioRPA",
        }
        self.logs_db.insert(entry)
        print(f"  [{nivel.upper():8s}] {mensagem}")

    def buscar_medicoes_recentes(self, horas: int = 24) -> list:
        """Busca medições clínicas das últimas N horas do banco relacional."""
        cursor = self.conn.execute("""
            SELECT m.*, p.nome as paciente_nome
            FROM medicoes_clinicas m
            JOIN pacientes p ON p.id = m.paciente_id
            ORDER BY m.timestamp_medicao DESC
            LIMIT 100
        """)
        return [dict(row) for row in cursor.fetchall()]

    def registrar_alerta(self, paciente_id: int, paciente_nome: str, alerta: dict):
        """Registra alerta no banco relacional e não relacional."""
        # Banco relacional
        self.conn.execute("""
            INSERT INTO alertas
                (paciente_id, tipo_alerta, nivel_gravidade, valor_medido, mensagem)
            VALUES (?, ?, ?, ?, ?)
        """, (
            paciente_id,
            alerta["tipo_alerta"],
            alerta["nivel_gravidade"],
            alerta.get("valor_medido", ""),
            alerta["mensagem"],
        ))
        self.conn.commit()

        # Banco não relacional (log enriquecido)
        self.alertas_db.insert({
            "run_id": self.run_id,
            "paciente_id": paciente_id,
            "paciente_nome": paciente_nome,
            **alerta,
            "origem": "CardioRPA",
            "processado": True,
        })

    def executar(self):
        """Ciclo principal de execução do robô."""
        print("\n" + "=" * 65)
        print(f"  CardioRPA — Execução #{self.run_id}")
        print(f"  {self.timestamp.strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 65)

        self.log("info", f"Iniciando ciclo de monitoramento — Run ID: {self.run_id}")

        # ── Passo 1: Leitura das medições ─────────────────────────────────
        self.log("info", "Lendo medições clínicas do banco relacional (SQLite)...")
        medicoes = self.buscar_medicoes_recentes()
        self.log("info", f"Total de medições encontradas: {len(medicoes)}")

        # ── Passo 2: Análise por paciente ─────────────────────────────────
        pacientes_processados = set()
        total_alertas = 0

        for medicao in medicoes:
            pid   = medicao["paciente_id"]
            nome  = medicao.get("paciente_nome", f"Paciente #{pid}")

            if pid not in pacientes_processados:
                print(f"\n  👤 Paciente: {nome} (ID: {pid})")
                pacientes_processados.add(pid)

            # Análise de IA nos dados vitais
            alertas_medicao = analisar_medicao(medicao)
            for alerta in alertas_medicao:
                self.registrar_alerta(pid, nome, alerta)
                total_alertas += 1
                print(f"    ⚠️  [{alerta['nivel_gravidade'].upper()}] "
                      f"{alerta['tipo_alerta']}: {alerta['valor_medido']}")

        # ── Passo 3: Análise de adesão ────────────────────────────────────
        self.log("info", "Analisando adesão ao tratamento...")
        cursor = self.conn.execute("SELECT id, nome FROM pacientes")
        for row in cursor.fetchall():
            alerta_adesao = analisar_adesao(self.conn, row["id"])
            if alerta_adesao:
                self.registrar_alerta(row["id"], row["nome"], alerta_adesao)
                total_alertas += 1
                print(f"  ⚠️  [{alerta_adesao['nivel_gravidade'].upper()}] "
                      f"{row['nome']}: {alerta_adesao['mensagem']}")

        # ── Passo 4: Resumo da execução ───────────────────────────────────
        duracao = (datetime.now() - self.timestamp).total_seconds()
        resumo = {
            "run_id": self.run_id,
            "medicoes_analisadas": len(medicoes),
            "pacientes_monitorados": len(pacientes_processados),
            "total_alertas_gerados": total_alertas,
            "duracao_segundos": round(duracao, 2),
            "status": "sucesso",
        }
        self.log("info", f"Execução concluída em {duracao:.2f}s", resumo)

        print(f"\n{'─'*65}")
        print(f"  ✅ Ciclo concluído:")
        print(f"     Medições analisadas : {len(medicoes)}")
        print(f"     Pacientes monitorados: {len(pacientes_processados)}")
        print(f"     Alertas gerados     : {total_alertas}")
        print(f"     Logs registrados    : {self.logs_db.count()}")
        print(f"     Alertas (NoSQL)     : {self.alertas_db.count()}")
        print(f"{'─'*65}")
        print(f"  📁 Banco relacional : {DB_PATH}")
        print(f"  📁 Logs (NoSQL)     : {LOG_PATH}")
        print(f"  📁 Alertas (NoSQL)  : {ALERTA_PATH}")
        print("=" * 65 + "\n")

        return resumo


# ─────────────────────────────────────────────────────────────────────────────
# ENTRADA PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    rpa = CardioRPA()
    rpa.executar()
