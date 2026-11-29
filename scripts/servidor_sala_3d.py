import http.server
import json
import os
import socketserver
import webbrowser
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = BASE_DIR / "dashboard"
REVISAO_DIR = BASE_DIR / "revisao"
STATUS_FILE = DASHBOARD_DIR / "status-agentes.json"
PSICOLOGA_CHAT_FILE = DASHBOARD_DIR / "psicologa-chat.json"
PSICOLOGA_MD_FILE = REVISAO_DIR / "duvidas_psicologa.md"
HOST = "127.0.0.1"
PORT = 8765

ALERTA_RISCO = (
    "violencia", "violência", "abuso", "agress", "autoles", "automutil",
    "suicid", "ameaça", "ameaca", "ferir", "machucar"
)


def agora_br() -> str:
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def garantir_status_inicial() -> None:
    if not STATUS_FILE.exists():
        inicial = {
            "atualizadoEm": agora_br(),
            "ultimoEvento": "Servidor local iniciado (aguardando hooks)",
            "agentes": {
                "coordenador": {"status": "esperando", "detalhe": "Aguardando próximo pedido"},
                "planejador": {"status": "esperando", "detalhe": "Aguardando demanda de aula"},
                "mensageiro": {"status": "esperando", "detalhe": "Aguardando envio ou lembrete"},
                "psicologa": {"status": "esperando", "detalhe": "Disponível para cuidar da sua saúde mental e bem-estar"},
            },
            "historico": ["Servidor local pronto para receber os hooks."],
        }
        STATUS_FILE.write_text(json.dumps(inicial, ensure_ascii=False, indent=2), encoding="utf-8")

    if not PSICOLOGA_CHAT_FILE.exists():
        chat_inicial = {
            "atualizadoEm": agora_br(),
            "mensagens": [
                {
                    "autor": "psicologa",
                    "texto": (
                        "Olá, professor! Este cantinho é dedicado exclusivamente à sua saúde mental, escuta e bem-estar. "
                        "Pode desabafar, respirar, se permitir sentir. "
                        "Este espaço é só seu. (Lembrete: não substitui psicoterapia profissional — CVV 188 em crises.)"
                    ),
                    "data": agora_br(),
                }
            ],
        }
        PSICOLOGA_CHAT_FILE.write_text(json.dumps(chat_inicial, ensure_ascii=False, indent=2), encoding="utf-8")


def atualizar_status_psicologa(novo_status: str, detalhe: str, evento_log: str) -> None:
    try:
        dados = json.loads(STATUS_FILE.read_text(encoding="utf-8")) if STATUS_FILE.exists() else {}
    except Exception:
        dados = {}

    agentes = dados.setdefault("agentes", {})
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


def gerar_orientacao_psicologa(pergunta: str) -> str:
    txt = pergunta.lower()

    if any(p in txt for p in ALERTA_RISCO):
        return (
            "⚠️ Percebo que o que você está carregando é muito pesado. Antes de qualquer coisa: você não precisa passar por isso sozinho(a).\n\n"
            "Se estiver em crise agora, ligue para o CVV — 188, gratuito, 24 horas, sigilo total. "
            "Você também pode procurar um profissional de saúde, o CAPS da sua cidade ou alguém de confiança perto de você. "
            "Existe cuidado disponível para você."
        )

    if any(p in txt for p in ("sobrecarg", "cansa", "exaust", "burnout", "esgot", "muito trabalho", "peso", "esgotad")):
        return (
            "Que bom que você trouxe isso aqui. Cansaço que se acumula assim pesa de verdade — e faz sentido você estar sentindo isso.\n\n"
            "Uma coisa de cada vez: o que é absolutamente essencial hoje? Só isso. O resto pode esperar.\n\n"
            "Se puder, dê uma pausa de 10 minutos longe de tudo — sai da cadeira, beba água, estira o pescoço. "
            "Parece pouco, mas o corpo agradece de verdade.\n\n"
            "Me conta mais: faz quanto tempo você está nesse ritmo?"
        )

    if any(p in txt for p in ("ansied", "preocup", "medo", "pressa", "pressão", "tensão", "nao consigo", "não consigo", "apertad")):
        return (
            "Essa sensação de aperto no peito, pensamentos que não param — eu entendo. Ansiedade em sala de aula tem um peso muito específico.\n\n"
            "Tente agora, se puder: inspire devagar por 4 segundos, segure um pouquinho, solte em 6. "
            "Faça isso 3 ou 4 vezes. Não resolve tudo, mas ajuda o corpo a sair do modo alerta.\n\n"
            "O que está pesando mais nessa semana? Pode me contar."
        )

    if any(p in txt for p in ("desligar", "sono", "dormir", "fim de semana", "casa", "culpa", "pausa", "descanso", "descansar")):
        return (
            "Descanso não é preguiça, nem abandono — é parte do trabalho de cuidar de gente. Você precisa disso.\n\n"
            "Uma dica que ajuda muito: crie um pequeno ritual de encerramento do dia. "
            "Pode ser fechar o computador com intenção, lavar o rosto, dar uma caminhada curta. "
            "O corpo entende esse sinal e vai desacelerando.\n\n"
            "Você tem conseguido fazer alguma coisa que te dá prazer fora da escola ultimamente?"
        )

    if any(p in txt for p in ("trist", "choran", "choro", "chorei", "solidão", "sozinho", "sozinha", "desmotiv", "sem vontade")):
        return (
            "Obrigada por compartilhar isso comigo. Tristeza que fica não deve ser ignorada — e está certo buscar esse espaço.\n\n"
            "Não precisa ter uma explicação perfeita para o que está sentindo. Às vezes o cansaço emocional é assim: difícil de nomear, mas real.\n\n"
            "Você está conseguindo conversar com alguém sobre isso fora daqui? Com um amigo, familiar ou profissional?"
        )

    if any(p in txt for p in ("raiv", "irritad", "frustrad", "nervos", "brav", "impacient")):
        return (
            "Irritação acumulada é sinal de que alguma coisa está esgotando você — e faz sentido. "
            "Professor carrega muito, e raramente tem espaço para reconhecer isso.\n\n"
            "O que aconteceu hoje que mexeu com você? Me conta sem filtro — aqui é um espaço seguro."
        )

    return (
        "Obrigada por estar aqui e por compartilhar um pouquinho de como você está.\n\n"
        "Este espaço é só seu — sem julgamento, sem pressa. "
        "Me conta mais: o que está pesando ou o que você precisaria nesse momento?"
    )


def salvar_registro_md(pergunta: str, resposta: str) -> None:
    REVISAO_DIR.mkdir(parents=True, exist_ok=True)
    cabecalho = "# Registro de acolhimento e bem-estar do professor\n\n> Espaço pessoal de escuta e cuidado emocional. Não substitui atendimento psicológico profissional.\n\n"
    if not PSICOLOGA_MD_FILE.exists():
        PSICOLOGA_MD_FILE.write_text(cabecalho, encoding="utf-8")

    bloco = (
        f"## {agora_br()}\n"
        f"- **Dúvida do professor:** {pergunta}\n"
        f"- **Orientação inicial:**\n\n{resposta}\n\n---\n\n"
    )
    with PSICOLOGA_MD_FILE.open("a", encoding="utf-8") as f:
        f.write(bloco)


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DASHBOARD_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_POST(self) -> None:
        if self.path != "/api/psicologa":
            self.send_error(404, "Rota não encontrada")
            return

        tamanho = int(self.headers.get("Content-Length", 0))
        bruto = self.rfile.read(tamanho).decode("utf-8", errors="replace")
        try:
            body = json.loads(bruto)
        except Exception:
            self.send_error(400, "JSON inválido")
            return

        acao = body.get("acao", "enviar")

        if acao == "limpar":
            chat_data = {
                "atualizadoEm": agora_br(),
                "mensagens": [
                    {
                        "autor": "psicologa",
                        "texto": "Conversa reiniciada. Este espaço é todo seu para falar sobre sua saúde mental, cansaço e bem-estar.",
                        "data": agora_br(),
                    }
                ],
            }
            PSICOLOGA_CHAT_FILE.write_text(json.dumps(chat_data, ensure_ascii=False, indent=2), encoding="utf-8")
            self._responder_json(chat_data)
            return

        pergunta = str(body.get("pergunta", "")).strip()
        if not pergunta:
            self.send_error(400, "Pergunta vazia")
            return

        atualizar_status_psicologa("trabalhando", "Respondendo dúvida do professor", "Psicóloga atendendo dúvida no dashboard")

        try:
            chat_data = json.loads(PSICOLOGA_CHAT_FILE.read_text(encoding="utf-8"))
        except Exception:
            chat_data = {"mensagens": []}

        resposta = gerar_orientacao_psicologa(pergunta)
        agora = agora_br()

        chat_data.setdefault("mensagens", []).append({"autor": "professor", "texto": pergunta, "data": agora})
        chat_data["mensagens"].append({"autor": "psicologa", "texto": resposta, "data": agora})
        chat_data["mensagens"] = chat_data["mensagens"][-30:]
        chat_data["atualizadoEm"] = agora

        PSICOLOGA_CHAT_FILE.write_text(json.dumps(chat_data, ensure_ascii=False, indent=2), encoding="utf-8")
        salvar_registro_md(pergunta, resposta)

        atualizar_status_psicologa("concluido", "Orientação entregue no chat do painel", "Psicóloga respondeu dúvida do professor")
        self._responder_json(chat_data)

    def _responder_json(self, obj: dict) -> None:
        payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args) -> None:
        pass


def main() -> None:
    garantir_status_inicial()
    os.chdir(DASHBOARD_DIR)

    class ReusableTCPServer(socketserver.TCPServer):
        allow_reuse_address = True

    with ReusableTCPServer((HOST, PORT), NoCacheHandler) as httpd:
        url = f"http://{HOST}:{PORT}/escola-3d.html"
        print("=" * 58)
        print("  Sala de Aula de Bolso - Servidor Local 3D")
        print(f"  Abra no navegador: {url}")
        print("  Deixe esta janela aberta enquanto usar o painel ao vivo.")
        print("  Para encerrar, feche esta janela ou aperte Ctrl+C.")
        print("=" * 58)
        try:
            webbrowser.open(url)
        except Exception:
            pass
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
