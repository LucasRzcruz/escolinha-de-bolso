"""Camada de dados (SQLite) do projeto Sala de Aula de Bolso.

Tudo roda localmente, em um unico arquivo (data/escolinha.db).
Sem dependencias externas alem da biblioteca padrao do Python.
"""
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_FILE = DATA_DIR / "escolinha.db"
STATUS_FILE = BASE_DIR / "dashboard" / "status-agentes.json"
PSICOLOGA_CHAT_FILE = BASE_DIR / "dashboard" / "psicologa-chat.json"
REVISAO_DIR = BASE_DIR / "revisao"
PSICOLOGA_MD_FILE = REVISAO_DIR / "duvidas_psicologa.md"

ALERTA_RISCO = (
    "violencia", "violência", "abuso", "agress", "autoles", "automutil",
    "suicid", "ameaça", "ameaca", "ferir", "machucar",
)


def agora_br() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def get_conn() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_FILE))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS turmas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            nivel TEXT NOT NULL,
            obs TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
            diagnostico TEXT DEFAULT '',
            adaptacao TEXT DEFAULT '',
            obs TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS horarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dia_semana TEXT NOT NULL,
            hora_inicio TEXT NOT NULL,
            hora_fim TEXT NOT NULL,
            turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
            disciplina TEXT NOT NULL DEFAULT 'História',
            sala TEXT DEFAULT '',
            obs TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS aulas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
            bimestre TEXT NOT NULL,
            numero TEXT NOT NULL,
            tema TEXT NOT NULL,
            explicacao TEXT DEFAULT '',
            interacao TEXT DEFAULT '',
            variacoes TEXT DEFAULT '',
            versao_visual TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Planejada',
            obs TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            aula_id INTEGER NOT NULL REFERENCES aulas(id) ON DELETE CASCADE,
            nota REAL,
            obs TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        """)
        conn.commit()
    finally:
        conn.close()


def seed_if_empty() -> None:
    """Insere dados mock de exemplo caso o banco esteja vazio."""
    conn = get_conn()
    try:
        cur = conn.execute("SELECT COUNT(*) AS c FROM turmas")
        if cur.fetchone()["c"] > 0:
            return

        agora = agora_br()
        # Turmas
        turmas = [
            ("7A", "7º ano A", "Fundamental 2", "Turma de História - Fundamental 2"),
            ("8B", "8º ano B", "Fundamental 2", "Turma com eventualidade de horário"),
            ("1EM", "1ª série EM", "Ensino Médio", "Turma de Ensino Médio"),
        ]
        turma_ids = {}
        for codigo, nome, nivel, obs in turmas:
            cur = conn.execute(
                "INSERT INTO turmas (codigo, nome, nivel, obs, created_at) VALUES (?,?,?,?,?)",
                (codigo, nome, nivel, obs, agora),
            )
            turma_ids[codigo] = cur.lastrowid

        # Alunos (mock, nomes ficticios para teste local)
        alunos = [
            ("7A-01", "Ana Souza", "7A", "TDAH - acompanhamento", "Atividade curta em blocos"),
            ("7A-02", "Bruno Lima", "7A", "", "Leitura guiada"),
            ("8B-01", "Carla Mendes", "8B", "Dislexia", "Versão visual curta"),
            ("8B-02", "Diego Rocha", "8B", "", ""),
            ("1EM-01", "Elisa Martins", "1EM", "", "Debate estruturado"),
        ]
        aluno_ids = {}
        for codigo, nome, tcode, diag, adapt in alunos:
            cur = conn.execute(
                "INSERT INTO alunos (codigo, nome, turma_id, diagnostico, adaptacao, obs, created_at) VALUES (?,?,?,?,?,?,?)",
                (codigo, nome, turma_ids[tcode], diag, adapt, "", agora),
            )
            aluno_ids[codigo] = cur.lastrowid

        # Horários
        horarios = [
            ("Segunda", "07:30", "08:20", "7A", "História", "Sala 12"),
            ("Quarta", "09:10", "10:00", "7A", "História", "Sala 12"),
            ("Terça", "10:10", "11:00", "8B", "História", "Sala 08"),
            ("Quinta", "13:30", "14:20", "1EM", "História", "Sala 21"),
        ]
        for dia, hi, hf, tcode, disc, sala in horarios:
            conn.execute(
                "INSERT INTO horarios (dia_semana, hora_inicio, hora_fim, turma_id, disciplina, sala, obs, created_at) VALUES (?,?,?,?,?,?,?,?)",
                (dia, hi, hf, turma_ids[tcode], disc, sala, "", agora),
            )

        # Aulas
        aulas = [
            ("7A", "1º bimestre", "Aula 1", "Monarquia Romana",
             "Apresentar a formação inicial de Roma e a fase da Monarquia.",
             "Dinâmica em dupla: comparar decisão concentrada vs. compartilhada.",
             "Blocos curtos de fala; tópicos diretos na lousa.",
             "Texto curto de 3 frases + marcar com X + circular palavras.",
             "Planejada"),
            ("8B", "1º bimestre", "Aula 1", "Organização social no mundo moderno",
             "Introduzir o tema do bimestre apresentando cotidiano dos grupos.",
             "Mapa mental coletivo no quadro.",
             "Condensar em 15 min em caso de eventualidade.",
             "Cartão visual com 4 palavras-guia + completar frases.",
             "Ajuste/Eventualidade"),
            ("1EM", "1º bimestre", "Aula 1", "Poder, memória e narrativa na Antiguidade Clássica",
             "Conversar sobre como relatos antigos misturam memória, mito e interesses políticos.",
             "Roda guiada por perguntas curtas; grupos de 3 montam síntese.",
             "Sortear duplas com pergunta-gancho se turma silenciosa.",
             "Resumo em tópicos curtos + múltipla escolha direta.",
             "Em andamento"),
        ]
        aula_ids = {}
        for tcode, bim, num, tema, expl, inter, var, vv, status in aulas:
            cur = conn.execute(
                "INSERT INTO aulas (turma_id, bimestre, numero, tema, explicacao, interacao, variacoes, versao_visual, status, obs, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (turma_ids[tcode], bim, num, tema, expl, inter, var, vv, status, "", agora),
            )
            aula_ids[(tcode, num)] = cur.lastrowid

        # Notas
        notas = [
            ("7A-01", ("7A", "Aula 1"), 7.5, "Participou bem"),
            ("7A-02", ("7A", "Aula 1"), 6.0, "Dificuldade de leitura"),
            ("8B-01", ("8B", "Aula 1"), 8.0, ""),
            ("1EM-01", ("1EM", "Aula 1"), 9.0, "Excelente debate"),
        ]
        for acode, akey, nota, obs in notas:
            aid = aula_ids[akey]
            conn.execute(
                "INSERT INTO notas (aluno_id, aula_id, nota, obs, created_at) VALUES (?,?,?,?,?)",
                (aluno_ids[acode], aid, nota, obs, agora),
            )

        conn.commit()
    finally:
        conn.close()


def row_to_dict(row) -> dict:
    return {k: row[k] for k in row.keys()}


# ---------- Helpers de leitura ----------

def listar_turmas() -> list:
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM turmas ORDER BY nome").fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


def buscar_turma(tid: int):
    conn = get_conn()
    try:
        r = conn.execute("SELECT * FROM turmas WHERE id=?", (tid,)).fetchone()
        return row_to_dict(r) if r else None
    finally:
        conn.close()


def criar_turma(dados: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO turmas (codigo, nome, nivel, obs, created_at) VALUES (?,?,?,?,?)",
            (dados["codigo"], dados["nome"], dados["nivel"], dados.get("obs", ""), agora_br()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def atualizar_turma(tid: int, dados: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE turmas SET codigo=?, nome=?, nivel=?, obs=? WHERE id=?",
            (dados["codigo"], dados["nome"], dados["nivel"], dados.get("obs", ""), tid),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def excluir_turma(tid: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM turmas WHERE id=?", (tid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def listar_alunos(turma_id=None) -> list:
    conn = get_conn()
    try:
        if turma_id:
            rows = conn.execute(
                "SELECT a.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM alunos a JOIN turmas t ON t.id=a.turma_id WHERE a.turma_id=? ORDER BY a.nome",
                (turma_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT a.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM alunos a JOIN turmas t ON t.id=a.turma_id ORDER BY a.nome"
            ).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


def buscar_aluno(aid: int):
    conn = get_conn()
    try:
        r = conn.execute(
            "SELECT a.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM alunos a JOIN turmas t ON t.id=a.turma_id WHERE a.id=?",
            (aid,),
        ).fetchone()
        return row_to_dict(r) if r else None
    finally:
        conn.close()


def criar_aluno(dados: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO alunos (codigo, nome, turma_id, diagnostico, adaptacao, obs, created_at) VALUES (?,?,?,?,?,?,?)",
            (dados["codigo"], dados["nome"], dados["turma_id"], dados.get("diagnostico", ""), dados.get("adaptacao", ""), dados.get("obs", ""), agora_br()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def atualizar_aluno(aid: int, dados: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE alunos SET codigo=?, nome=?, turma_id=?, diagnostico=?, adaptacao=?, obs=? WHERE id=?",
            (dados["codigo"], dados["nome"], dados["turma_id"], dados.get("diagnostico", ""), dados.get("adaptacao", ""), dados.get("obs", ""), aid),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def excluir_aluno(aid: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM alunos WHERE id=?", (aid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def listar_horarios(turma_id=None) -> list:
    conn = get_conn()
    try:
        if turma_id:
            rows = conn.execute(
                "SELECT h.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM horarios h JOIN turmas t ON t.id=h.turma_id WHERE h.turma_id=? ORDER BY h.dia_semana, h.hora_inicio",
                (turma_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT h.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM horarios h JOIN turmas t ON t.id=h.turma_id ORDER BY h.dia_semana, h.hora_inicio"
            ).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


def buscar_horario(hid: int):
    conn = get_conn()
    try:
        r = conn.execute(
            "SELECT h.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM horarios h JOIN turmas t ON t.id=h.turma_id WHERE h.id=?",
            (hid,),
        ).fetchone()
        return row_to_dict(r) if r else None
    finally:
        conn.close()


def criar_horario(dados: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO horarios (dia_semana, hora_inicio, hora_fim, turma_id, disciplina, sala, obs, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (dados["dia_semana"], dados["hora_inicio"], dados["hora_fim"], dados["turma_id"], dados.get("disciplina", "História"), dados.get("sala", ""), dados.get("obs", ""), agora_br()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def atualizar_horario(hid: int, dados: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE horarios SET dia_semana=?, hora_inicio=?, hora_fim=?, turma_id=?, disciplina=?, sala=?, obs=? WHERE id=?",
            (dados["dia_semana"], dados["hora_inicio"], dados["hora_fim"], dados["turma_id"], dados.get("disciplina", "História"), dados.get("sala", ""), dados.get("obs", ""), hid),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def excluir_horario(hid: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM horarios WHERE id=?", (hid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def listar_aulas(turma_id=None, bimestre=None) -> list:
    conn = get_conn()
    try:
        sql = "SELECT a.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM aulas a JOIN turmas t ON t.id=a.turma_id WHERE 1=1"
        params = []
        if turma_id:
            sql += " AND a.turma_id=?"
            params.append(turma_id)
        if bimestre:
            sql += " AND a.bimestre=?"
            params.append(bimestre)
        sql += " ORDER BY a.id"
        rows = conn.execute(sql, params).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


def buscar_aula(aid: int):
    conn = get_conn()
    try:
        r = conn.execute(
            "SELECT a.*, t.nome AS turma_nome, t.codigo AS turma_codigo FROM aulas a JOIN turmas t ON t.id=a.turma_id WHERE a.id=?",
            (aid,),
        ).fetchone()
        return row_to_dict(r) if r else None
    finally:
        conn.close()


def criar_aula(dados: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO aulas (turma_id, bimestre, numero, tema, explicacao, interacao, variacoes, versao_visual, status, obs, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (dados["turma_id"], dados["bimestre"], dados["numero"], dados["tema"],
             dados.get("explicacao", ""), dados.get("interacao", ""), dados.get("variacoes", ""),
             dados.get("versao_visual", ""), dados.get("status", "Planejada"), dados.get("obs", ""), agora_br()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def atualizar_aula(aid: int, dados: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE aulas SET turma_id=?, bimestre=?, numero=?, tema=?, explicacao=?, interacao=?, variacoes=?, versao_visual=?, status=?, obs=? WHERE id=?",
            (dados["turma_id"], dados["bimestre"], dados["numero"], dados["tema"],
             dados.get("explicacao", ""), dados.get("interacao", ""), dados.get("variacoes", ""),
             dados.get("versao_visual", ""), dados.get("status", "Planejada"), dados.get("obs", ""), aid),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def excluir_aula(aid: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM aulas WHERE id=?", (aid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def listar_notas(aluno_id=None, aula_id=None) -> list:
    conn = get_conn()
    try:
        sql = """SELECT n.*, a.nome AS aluno_nome, a.codigo AS aluno_codigo,
                        u.tema AS aula_tema, u.numero AS aula_numero, t.nome AS turma_nome
                 FROM notas n
                 JOIN alunos a ON a.id=n.aluno_id
                 JOIN aulas u ON u.id=n.aula_id
                 JOIN turmas t ON t.id=u.turma_id
                 WHERE 1=1"""
        params = []
        if aluno_id:
            sql += " AND n.aluno_id=?"
            params.append(aluno_id)
        if aula_id:
            sql += " AND n.aula_id=?"
            params.append(aula_id)
        sql += " ORDER BY n.id"
        rows = conn.execute(sql, params).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


def buscar_nota(nid: int):
    conn = get_conn()
    try:
        r = conn.execute(
            """SELECT n.*, a.nome AS aluno_nome, a.codigo AS aluno_codigo,
                      u.tema AS aula_tema, u.numero AS aula_numero, t.nome AS turma_nome
               FROM notas n JOIN alunos a ON a.id=n.aluno_id JOIN aulas u ON u.id=n.aula_id JOIN turmas t ON t.id=u.turma_id
               WHERE n.id=?""",
            (nid,),
        ).fetchone()
        return row_to_dict(r) if r else None
    finally:
        conn.close()


def criar_nota(dados: dict) -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO notas (aluno_id, aula_id, nota, obs, created_at) VALUES (?,?,?,?,?)",
            (dados["aluno_id"], dados["aula_id"], dados.get("nota"), dados.get("obs", ""), agora_br()),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def atualizar_nota(nid: int, dados: dict) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute(
            "UPDATE notas SET aluno_id=?, aula_id=?, nota=?, obs=? WHERE id=?",
            (dados["aluno_id"], dados["aula_id"], dados.get("nota"), dados.get("obs", ""), nid),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def excluir_nota(nid: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM notas WHERE id=?", (nid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# ---------- Psicologa / status ----------

def gerar_orientacao_psicologa(pergunta: str) -> str:
    txt = pergunta.lower()
    if any(p in txt for p in ALERTA_RISCO):
        return (
            "Percebo que o que voce esta carregando e muito pesado. Antes de qualquer coisa: voce nao precisa passar por isso sozinho(a).\n\n"
            "Se estiver em crise agora, ligue para o CVV - 188, gratuito, 24 horas, sigilo total. "
            "Voce tambem pode procurar um profissional de saude, o CAPS da sua cidade ou alguem de confianca perto de voce."
        )
    if any(p in txt for p in ("sobrecarg", "cansa", "exaust", "burnout", "esgot", "muito trabalho", "peso")):
        return (
            "Que bom que voce trouxe isso aqui. Cansaco que se acumula assim pesa de verdade.\n\n"
            "Uma coisa de cada vez: o que e absolutamente essencial hoje? So isso. O resto pode esperar.\n\n"
            "Se puder, dê uma pausa de 10 minutos longe de tudo - beba agua, estire o pescoco.\n\n"
            "Me conta mais: faz quanto tempo voce esta nesse ritmo?"
        )
    if any(p in txt for p in ("ansied", "preocup", "medo", "pressa", "tensão", "tensao", "nao consigo", "não consigo", "apertad")):
        return (
            "Essa sensacao de aperto, pensamentos que nao param - eu entendo. Ansiedade em sala de aula tem um peso muito especifico.\n\n"
            "Tente agora: inspire devagar por 4 segundos, segure um pouco, solte em 6. Faça 3 ou 4 vezes.\n\n"
            "O que esta pesando mais nessa semana? Pode me contar."
        )
    if any(p in txt for p in ("desligar", "sono", "dormir", "fim de semana", "casa", "culpa", "pausa", "descanso", "descansar")):
        return (
            "Descanso nao e preguica, nem abandono - e parte do trabalho de cuidar de gente. Voce precisa disso.\n\n"
            "Uma dica: crie um pequeno ritual de encerramento do dia. Pode ser fechar o computador com intencao, lavar o rosto.\n\n"
            "Voce tem conseguido fazer algo que te dá prazer fora da escola ultimamente?"
        )
    if any(p in txt for p in ("trist", "choran", "choro", "chorei", "solidão", "solidao", "sozinho", "sozinha", "desmotiv", "sem vontade")):
        return (
            "Obrigada por compartilhar isso comigo. Tristeza que fica nao deve ser ignorada.\n\n"
            "Nao precisa ter uma explicacao perfeita. As vezes o cansaco emocional e assim: dificil de nomear, mas real.\n\n"
            "Voce esta conseguindo conversar com alguem sobre isso fora daqui?"
        )
    if any(p in txt for p in ("raiv", "irritad", "frustrad", "nervos", "brav", "impacient")):
        return (
            "Irritacao acumulada e sinal de que alguma coisa esta esgotando voce - e faz sentido.\n\n"
            "O que aconteceu hoje que mexeu com voce? Me conta sem filtro - aqui e um espaco seguro."
        )
    return (
        "Obrigada por estar aqui e por compartilhar um pouquinho de como voce esta.\n\n"
        "Este espaco e so seu - sem julgamento, sem pressa. Me conta mais: o que esta pesando ou o que voce precisaria nesse momento?"
    )


def atualizar_status_psicologa(novo_status: str, detalhe: str, evento_log: str) -> None:
    try:
        dados = json.loads(STATUS_FILE.read_text(encoding="utf-8")) if STATUS_FILE.exists() else {}
    except Exception:
        dados = {}
    agentes = dados.setdefault("agentes", {})
    agentes.setdefault("psicologa", {})
    agentes["psicologa"] = {"status": novo_status, "detalhe": detalhe}
    dados["atualizadoEm"] = agora_br()
    dados["ultimoEvento"] = evento_log
    hora = datetime.now().strftime("%H:%M:%S")
    hist = dados.get("historico", [])
    hist.insert(0, f"[{hora}] {evento_log}")
    dados["historico"] = hist[:12]
    tmp = STATUS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, STATUS_FILE)


def salvar_registro_md(pergunta: str, resposta: str) -> None:
    REVISAO_DIR.mkdir(parents=True, exist_ok=True)
    cabecalho = "# Registro de acolhimento e bem-estar do professor\n\n> Espaco pessoal de escuta e cuidado emocional. Nao substitui atendimento psicologico profissional.\n\n"
    if not PSICOLOGA_MD_FILE.exists():
        PSICOLOGA_MD_FILE.write_text(cabecalho, encoding="utf-8")
    bloco = f"## {agora_br()}\n- **Duvida do professor:** {pergunta}\n- **Orientacao inicial:**\n\n{resposta}\n\n---\n\n"
    with PSICOLOGA_MD_FILE.open("a", encoding="utf-8") as f:
        f.write(bloco)