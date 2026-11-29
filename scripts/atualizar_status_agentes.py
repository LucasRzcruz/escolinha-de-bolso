import json
import os
import sys
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATUS_FILE = BASE_DIR / "dashboard" / "status-agentes.json"

PSICOLOGA_KEYWORDS = (
    "psicolog",
    "saúde mental",
    "saude mental",
    "bem-estar",
    "bem estar",
    "cansa",
    "estress",
    "sobrecarga",
    "ansiedade",
    "desabafo",
    "burnout",
    "esgotamento",
    "pausa",
    "descanso",
)


def agora_br() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def estado_inicial() -> dict:
    return {
        "atualizadoEm": agora_br(),
        "ultimoEvento": "Sistema inicializado",
        "agentes": {
            "coordenador": {
                "status": "esperando",
                "detalhe": "Aguardando próximo pedido",
            },
            "planejador": {
                "status": "esperando",
                "detalhe": "Aguardando demanda de aula ou material",
            },
            "mensageiro": {
                "status": "esperando",
                "detalhe": "Aguardando envio ou lembrete",
            },
            "psicologa": {
                "status": "esperando",
                "detalhe": "Disponível para cuidar da sua saúde mental e bem-estar",
            },
        },
        "historico": [],
    }


def carregar_estado() -> dict:
    if not STATUS_FILE.exists():
        return estado_inicial()
    try:
        dados = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
        base = estado_inicial()
        if isinstance(dados.get("agentes"), dict):
            for k, v in base["agentes"].items():
                if k in dados["agentes"] and isinstance(dados["agentes"][k], dict):
                    base["agentes"][k].update(dados["agentes"][k])
        if isinstance(dados.get("historico"), list):
            base["historico"] = dados["historico"][:12]
        return base
    except Exception:
        return estado_inicial()


def registrar_historico(estado: dict, mensagem: str) -> None:
    hora = datetime.now().strftime("%H:%M:%S")
    entrada = f"[{hora}] {mensagem}"
    hist = estado.get("historico", [])
    if not hist or hist[0] != entrada:
        hist.insert(0, entrada)
    estado["historico"] = hist[:12]


def definir_status(estado: dict, agente_id: str, status: str, detalhe: str) -> None:
    ag = estado["agentes"].get(agente_id)
    if not ag:
        return
    ag["status"] = status
    ag["detalhe"] = detalhe


def processar_evento(payload: dict, estado: dict) -> str:
    evento = payload.get("hookEventName", "")
    agentes = estado["agentes"]

    if evento == "SessionStart":
        for aid in agentes:
            definir_status(estado, aid, "esperando", "Sessão iniciada")
        definir_status(estado, "coordenador", "trabalhando", "Sessão iniciada — pronto para coordenar")
        return "Sessão iniciada (SessionStart)"

    if evento == "PreInvocation":
        # No início de uma nova rodada, quem estava em concluídos volta a esperar sua vez
        for aid, info in agentes.items():
            if info.get("status") == "concluido":
                definir_status(estado, aid, "esperando", "Aguardando nova tarefa")

        texto_usuario = str(payload.get("lastUserInput", "")).lower()
        if any(p in texto_usuario for p in PSICOLOGA_KEYWORDS):
            definir_status(estado, "psicologa", "trabalhando", "Acolhendo e apoiando a saúde mental do professor")
            definir_status(estado, "coordenador", "trabalhando", "Organizando atendimento com a equipe")
            return "Psicóloga e Coordenador acionados (PreInvocation)"

        definir_status(estado, "coordenador", "trabalhando", "Lendo pedido e coordenando a equipe")
        return "Coordenador analisando pedido (PreInvocation)"

    if evento == "PostToolUse":
        tool = payload.get("toolCall") or {}
        nome_tool = str(tool.get("name", ""))
        args = tool.get("args") or {}
        caminho = str(args.get("Path", "") or args.get("CommandLine", "")).lower()

        if nome_tool in ("write_file", "edit_file"):
            nome_arq = Path(str(args.get("Path", "arquivo"))).name
            if "revisao" in caminho or "horario" in caminho:
                definir_status(estado, "mensageiro", "trabalhando", f"Atualizando {nome_arq}")
                return f"Mensageiro editando {nome_arq}"
            definir_status(estado, "planejador", "trabalhando", f"Preparando {nome_arq}")
            return f"Planejador trabalhando em {nome_arq}"

        if nome_tool in ("schedule",):
            definir_status(estado, "mensageiro", "trabalhando", "Organizando lembrete/agendamento")
            return "Mensageiro configurando agendamento"

        if nome_tool in ("invoke_subagent", "send_message"):
            prompt_txt = str(args.get("Prompt", "") or args.get("Role", "")).lower()
            if any(p in prompt_txt for p in PSICOLOGA_KEYWORDS):
                definir_status(estado, "psicologa", "trabalhando", "Apoio à saúde mental do professor")
                return "Psicóloga em atendimento"
            definir_status(estado, "planejador", "trabalhando", "Executando tarefa delegada")
            return "Planejador em tarefa delegada"

        if nome_tool in ("read_file", "search_web", "search_marketplace", "run_command", "list_resources"):
            definir_status(estado, "coordenador", "trabalhando", f"Consultando informações ({nome_tool})")
            return f"Coordenador usando {nome_tool}"

        definir_status(estado, "coordenador", "trabalhando", f"Executando {nome_tool or 'etapa'}")
        return f"Ação concluída: {nome_tool or 'etapa'}"

    if evento == "Stop":
        movidos = []
        for aid, info in agentes.items():
            if info.get("status") == "trabalhando":
                definir_status(estado, aid, "concluido", "Entrega finalizada — aguardando revisão")
                movidos.append(aid)
        if not movidos:
            definir_status(estado, "coordenador", "concluido", "Resposta finalizada")
        return "Execução encerrada (Stop)"

    return f"Evento recebido: {evento or 'desconhecido'}"


def salvar_atomico(estado: dict) -> None:
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = STATUS_FILE.with_suffix(".json.tmp")
    tmp_file.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_file, STATUS_FILE)


def main() -> None:
    bruto = ""
    try:
        if not sys.stdin.isatty():
            bruto = sys.stdin.read()
    except Exception:
        bruto = ""

    payload = {}
    if bruto.strip():
        try:
            payload = json.loads(bruto)
        except Exception:
            payload = {}

    estado = carregar_estado()
    resumo = processar_evento(payload, estado)
    estado["atualizadoEm"] = agora_br()
    estado["ultimoEvento"] = resumo
    registrar_historico(estado, resumo)
    salvar_atomico(estado)

    # Contrato dos hooks do Antigravity: retornar JSON válido em stdout
    sys.stdout.write("{}\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
