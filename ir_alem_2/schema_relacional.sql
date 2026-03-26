-- ============================================================
-- CardioIA — IR ALÉM 2: Banco de Dados Relacional (SQLite)
-- schema_relacional.sql
-- Fase 5 — Automação Inteligente com RPA, IA e Dados Híbridos
-- ============================================================

-- ── Tabela: pacientes ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pacientes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            TEXT    NOT NULL,
    cpf             TEXT    UNIQUE NOT NULL,
    data_nascimento DATE    NOT NULL,
    sexo            TEXT    CHECK(sexo IN ('M', 'F', 'O')),
    telefone        TEXT,
    email           TEXT,
    data_cadastro   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── Tabela: medicamentos ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS medicamentos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL UNIQUE,
    classe      TEXT,
    descricao   TEXT
);

-- ── Tabela: medicamentos_paciente ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS medicamentos_paciente (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id    INTEGER REFERENCES pacientes(id) ON DELETE CASCADE,
    medicamento_id INTEGER REFERENCES medicamentos(id),
    dose           TEXT,
    frequencia     TEXT,
    inicio         DATE,
    ativo          BOOLEAN DEFAULT 1
);

-- ── Tabela: medicoes_clinicas ─────────────────────────────────────────────
-- Armazena leituras periódicas de sinais vitais dos pacientes
CREATE TABLE IF NOT EXISTS medicoes_clinicas (
    id                INTEGER  PRIMARY KEY AUTOINCREMENT,
    paciente_id       INTEGER  REFERENCES pacientes(id) ON DELETE CASCADE,
    timestamp_medicao DATETIME DEFAULT CURRENT_TIMESTAMP,
    pressao_sistolica INTEGER,   -- mmHg
    pressao_diastolica INTEGER,  -- mmHg
    frequencia_cardiaca INTEGER, -- bpm
    saturacao_o2      REAL,      -- %
    temperatura       REAL,      -- °C
    glicemia          INTEGER,   -- mg/dL
    peso_kg           REAL,
    origem            TEXT DEFAULT 'manual'  -- manual | dispositivo | importacao
);

-- ── Tabela: alertas ──────────────────────────────────────────────────────
-- Registra alertas gerados pelo robô de monitoramento
CREATE TABLE IF NOT EXISTS alertas (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id     INTEGER REFERENCES pacientes(id) ON DELETE SET NULL,
    timestamp_alerta DATETIME DEFAULT CURRENT_TIMESTAMP,
    tipo_alerta     TEXT NOT NULL,  -- hipertensao | taquicardia | hipoxia | etc.
    nivel_gravidade TEXT CHECK(nivel_gravidade IN ('baixo', 'medio', 'alto', 'critico')),
    valor_medido    TEXT,
    valor_referencia TEXT,
    mensagem        TEXT,
    resolvido       BOOLEAN DEFAULT 0,
    timestamp_resolucao DATETIME
);

-- ── Tabela: adesao_tratamento ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS adesao_tratamento (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id     INTEGER REFERENCES pacientes(id) ON DELETE CASCADE,
    data_registro   DATE    DEFAULT CURRENT_DATE,
    tomou_medicacao BOOLEAN,
    observacao      TEXT
);

-- ── Dados de exemplo ─────────────────────────────────────────────────────

INSERT OR IGNORE INTO pacientes (nome, cpf, data_nascimento, sexo, telefone, email) VALUES
    ('Maria Santos',   '111.222.333-01', '1954-03-12', 'F', '(11) 91234-5678', 'maria@email.com'),
    ('Carlos Oliveira','444.555.666-02', '1968-07-25', 'M', '(11) 98765-4321', 'carlos@email.com'),
    ('Fernanda Costa', '777.888.999-03', '1981-11-08', 'F', '(11) 95555-1234', 'fernanda@email.com');

INSERT OR IGNORE INTO medicamentos (nome, classe, descricao) VALUES
    ('Losartana',    'BRA',             'Bloqueador do receptor de angiotensina II'),
    ('Furosemida',   'Diurético',       'Diurético de alça — controle de edema'),
    ('Metoprolol',   'Betabloqueador',  'Reduz frequência cardíaca e pressão arterial'),
    ('Atorvastatina','Estatina',        'Controle do colesterol LDL'),
    ('Atenolol',     'Betabloqueador',  'Anti-hipertensivo e antianginoso'),
    ('Captopril',    'IECA',            'Inibidor da enzima conversora de angiotensina');

-- Medições simuladas para os últimos 7 dias
INSERT OR IGNORE INTO medicoes_clinicas
    (paciente_id, pressao_sistolica, pressao_diastolica, frequencia_cardiaca, saturacao_o2, glicemia) VALUES
    (1, 165, 95, 98, 88.5, 110),   -- Maria: pressão alta + saturação baixa
    (1, 158, 92, 101, 89.0, 108),
    (1, 172, 100, 105, 87.5, 115), -- piora progressiva
    (2, 138, 88, 72, 97.0, 95),    -- Carlos: controle razoável
    (2, 145, 90, 75, 96.5, 100),
    (3, 128, 82, 68, 98.0, 90),    -- Fernanda: bem controlada
    (3, 125, 80, 66, 98.5, 88);

INSERT OR IGNORE INTO adesao_tratamento (paciente_id, data_registro, tomou_medicacao, observacao) VALUES
    (1, DATE('now', '-6 days'), 1, NULL),
    (1, DATE('now', '-5 days'), 1, NULL),
    (1, DATE('now', '-4 days'), 0, 'Esqueceu a medicação da tarde'),
    (1, DATE('now', '-3 days'), 1, NULL),
    (1, DATE('now', '-2 days'), 0, 'Não tinha o medicamento'),
    (2, DATE('now', '-2 days'), 1, NULL),
    (3, DATE('now', '-1 days'), 1, NULL);
