"""Servidor local (biblioteca padrao) do projeto Sala de Aula de Bolso.

Roda em 127.0.0.1:8765 e oferece:
  - API REST (JSON) para cadastro de turmas, alunos, horarios, aulas e notas
  - Endpoints de apoio: status dos agentes e chat da psicologa
  - Arquivos estaticos (dashboard, pagina principal, etc.)

Uso: python backend/server.py
"""
import json
import os
import sys
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import backend.database as db  # noqa: E402

HOST = "127.0.0.1"
PORT = 8765


def enviar_json(handler, obj, status=200):
    payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(payload)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(payload)


def ler_body_json(handler):
    tamanho = int(handler.headers.get("Content-Length", 0))
    bruto = handler.rfile.read(tamanho).decode("utf-8", errors="replace") if tamanho else ""
    if not bruto.strip():
        return {}
    return json.loads(bruto)


def rota_api(handler, method, path, query):
    # path ja sem /api
    partes = [p for p in path.split("/") if p]
    # /health
    if partes == ["health"]:
        enviar_json(handler, {"ok": True, "servidor": "Sala de Aula de Bolso", "hora": db.agora_br()})
        return True

    # /status-agentes
    if partes == ["status-agentes"]:
        if method == "GET":
            sf = BASE_DIR / "dashboard" / "status-agentes.json"
            try:
                dados = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
            except Exception:
                dados = {}
            enviar_json(handler, dados)
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            # aceita atualizacao parcial de um agente
            agente = body.get("agente")
            status = body.get("status")
            detalhe = body.get("detalhe")
            evento = body.get("evento", "Atualizacao manual")
            if agente and status:
                sf = BASE_DIR / "dashboard" / "status-agentes.json"
                try:
                    dados = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
                except Exception:
                    dados = {}
                agentes = dados.setdefault("agentes", {})
                agentes.setdefault(agente, {})
                agentes[agente]["status"] = status
                if detalhe:
                    agentes[agente]["detalhe"] = detalhe
                dados["atualizadoEm"] = db.agora_br()
                dados["ultimoEvento"] = evento
                hora = __import__("datetime").datetime.now().strftime("%H:%M:%S")
                hist = dados.get("historico", [])
                hist.insert(0, f"[{hora}] {evento}")
                dados["historico"] = hist[:12]
                tmp = sf.with_suffix(".json.tmp")
                tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
                os.replace(tmp, sf)
                enviar_json(handler, dados)
                return True
            enviar_json(handler, {"erro": "agente e status obrigatorios"}, 400)
            return True

    # /psicologa
    if partes == ["psicologa"]:
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            acao = body.get("acao", "enviar")
            chat_file = BASE_DIR / "dashboard" / "psicologa-chat.json"
            if acao == "limpar":
                chat_data = {
                    "atualizadoEm": db.agora_br(),
                    "mensagens": [{
                        "autor": "psicologa",
                        "texto": "Conversa reiniciada. Este espaco e todo seu para falar sobre sua saude mental, cansaco e bem-estar.",
                        "data": db.agora_br(),
                    }],
                }
                chat_file.write_text(json.dumps(chat_data, ensure_ascii=False, indent=2), encoding="utf-8")
                db.atualizar_status_psicologa("concluido", "Conversa reiniciada", "Psicologa reiniciou conversa")
                enviar_json(handler, chat_data)
                return True
            pergunta = str(body.get("pergunta", "")).strip()
            if not pergunta:
                enviar_json(handler, {"erro": "Pergunta vazia"}, 400)
                return True
            db.atualizar_status_psicologa("trabalhando", "Respondendo duvida do professor", "Psicologa atendendo duvida no painel")
            try:
                chat_data = json.loads(chat_file.read_text(encoding="utf-8"))
            except Exception:
                chat_data = {"mensagens": []}
            resposta = db.gerar_orientacao_psicologa(pergunta)
            agora = db.agora_br()
            chat_data.setdefault("mensagens", []).append({"autor": "professor", "texto": pergunta, "data": agora})
            chat_data["mensagens"].append({"autor": "psicologa", "texto": resposta, "data": agora})
            chat_data["mensagens"] = chat_data["mensagens"][-30:]
            chat_data["atualizadoEm"] = agora
            chat_file.write_text(json.dumps(chat_data, ensure_ascii=False, indent=2), encoding="utf-8")
            db.salvar_registro_md(pergunta, resposta)
            db.atualizar_status_psicologa("concluido", "Orientacao entregue no chat do painel", "Psicologa respondeu duvida do professor")
            enviar_json(handler, chat_data)
            return True
        if method == "GET":
            chat_file = BASE_DIR / "dashboard" / "psicologa-chat.json"
            try:
                dados = json.loads(chat_file.read_text(encoding="utf-8")) if chat_file.exists() else {"mensagens": []}
            except Exception:
                dados = {"mensagens": []}
            enviar_json(handler, dados)
            return True

    # ---------- CRUD genericos ----------
    # /turmas
    if partes == ["turmas"]:
        if method == "GET":
            enviar_json(handler, db.listar_turmas())
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if not body.get("codigo") or not body.get("nome") or not body.get("nivel"):
                enviar_json(handler, {"erro": "codigo, nome e nivel obrigatorios"}, 400)
                return True
            try:
                nid = db.criar_turma(body)
            except Exception as e:
                enviar_json(handler, {"erro": str(e)}, 400)
                return True
            enviar_json(handler, db.buscar_turma(nid), 201)
            return True

    if len(partes) == 2 and partes[0] == "turmas":
        tid = _int(partes[1])
        if tid is None:
            return False
        if method == "GET":
            obj = db.buscar_turma(tid)
            if obj is None:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            else:
                enviar_json(handler, obj)
            return True
        if method == "PUT":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if db.atualizar_turma(tid, body):
                enviar_json(handler, db.buscar_turma(tid))
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True
        if method == "DELETE":
            if db.excluir_turma(tid):
                enviar_json(handler, {"ok": True})
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True

    # /alunos
    if partes == ["alunos"]:
        if method == "GET":
            turma_id = query.get("turma_id")
            tid = int(turma_id[0]) if turma_id and turma_id[0].isdigit() else None
            enviar_json(handler, db.listar_alunos(tid))
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if not body.get("codigo") or not body.get("nome") or not body.get("turma_id"):
                enviar_json(handler, {"erro": "codigo, nome e turma_id obrigatorios"}, 400)
                return True
            try:
                nid = db.criar_aluno(body)
            except Exception as e:
                enviar_json(handler, {"erro": str(e)}, 400)
                return True
            enviar_json(handler, db.buscar_aluno(nid), 201)
            return True

    if len(partes) == 2 and partes[0] == "alunos":
        aid = _int(partes[1])
        if aid is None:
            return False
        if method == "GET":
            obj = db.buscar_aluno(aid)
            if obj is None:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            else:
                enviar_json(handler, obj)
            return True
        if method == "PUT":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if db.atualizar_aluno(aid, body):
                enviar_json(handler, db.buscar_aluno(aid))
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True
        if method == "DELETE":
            if db.excluir_aluno(aid):
                enviar_json(handler, {"ok": True})
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True

    # /horarios
    if partes == ["horarios"]:
        if method == "GET":
            turma_id = query.get("turma_id")
            tid = int(turma_id[0]) if turma_id and turma_id[0].isdigit() else None
            enviar_json(handler, db.listar_horarios(tid))
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if not body.get("dia_semana") or not body.get("hora_inicio") or not body.get("hora_fim") or not body.get("turma_id"):
                enviar_json(handler, {"erro": "dia_semana, hora_inicio, hora_fim e turma_id obrigatorios"}, 400)
                return True
            try:
                nid = db.criar_horario(body)
            except Exception as e:
                enviar_json(handler, {"erro": str(e)}, 400)
                return True
            enviar_json(handler, db.buscar_horario(nid), 201)
            return True

    if len(partes) == 2 and partes[0] == "horarios":
        hid = _int(partes[1])
        if hid is None:
            return False
        if method == "GET":
            obj = db.buscar_horario(hid)
            if obj is None:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            else:
                enviar_json(handler, obj)
            return True
        if method == "PUT":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if db.atualizar_horario(hid, body):
                enviar_json(handler, db.buscar_horario(hid))
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True
        if method == "DELETE":
            if db.excluir_horario(hid):
                enviar_json(handler, {"ok": True})
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True

    # /aulas
    if partes == ["aulas"]:
        if method == "GET":
            turma_id = query.get("turma_id")
            bimestre = query.get("bimestre")
            tid = int(turma_id[0]) if turma_id and turma_id[0].isdigit() else None
            bim = bimestre[0] if bimestre else None
            enviar_json(handler, db.listar_aulas(tid, bim))
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if not body.get("turma_id") or not body.get("bimestre") or not body.get("numero") or not body.get("tema"):
                enviar_json(handler, {"erro": "turma_id, bimestre, numero e tema obrigatorios"}, 400)
                return True
            try:
                nid = db.criar_aula(body)
            except Exception as e:
                enviar_json(handler, {"erro": str(e)}, 400)
                return True
            enviar_json(handler, db.buscar_aula(nid), 201)
            return True

    if len(partes) == 2 and partes[0] == "aulas":
        aid = _int(partes[1])
        if aid is None:
            return False
        if method == "GET":
            obj = db.buscar_aula(aid)
            if obj is None:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            else:
                enviar_json(handler, obj)
            return True
        if method == "PUT":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if db.atualizar_aula(aid, body):
                enviar_json(handler, db.buscar_aula(aid))
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True
        if method == "DELETE":
            if db.excluir_aula(aid):
                enviar_json(handler, {"ok": True})
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True

    # /notas
    if partes == ["notas"]:
        if method == "GET":
            aluno_id = query.get("aluno_id")
            aula_id = query.get("aula_id")
            aid = int(aluno_id[0]) if aluno_id and aluno_id[0].isdigit() else None
            uid = int(aula_id[0]) if aula_id and aula_id[0].isdigit() else None
            enviar_json(handler, db.listar_notas(aid, uid))
            return True
        if method == "POST":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if not body.get("aluno_id") or not body.get("aula_id"):
                enviar_json(handler, {"erro": "aluno_id e aula_id obrigatorios"}, 400)
                return True
            try:
                nid = db.criar_nota(body)
            except Exception as e:
                enviar_json(handler, {"erro": str(e)}, 400)
                return True
            enviar_json(handler, db.buscar_nota(nid), 201)
            return True

    if len(partes) == 2 and partes[0] == "notas":
        nid = _int(partes[1])
        if nid is None:
            return False
        if method == "GET":
            obj = db.buscar_nota(nid)
            if obj is None:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            else:
                enviar_json(handler, obj)
            return True
        if method == "PUT":
            try:
                body = ler_body_json(handler)
            except Exception:
                enviar_json(handler, {"erro": "JSON invalido"}, 400)
                return True
            if db.atualizar_nota(nid, body):
                enviar_json(handler, db.buscar_nota(nid))
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True
        if method == "DELETE":
            if db.excluir_nota(nid):
                enviar_json(handler, {"ok": True})
            else:
                enviar_json(handler, {"erro": "nao encontrado"}, 404)
            return True

    return False


def _int(v):
    try:
        return int(v)
    except (ValueError, TypeError):
        return None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        pass

    def _tratar_api(self, method):
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        if not path.startswith("/api/"):
            return False
        api_path = path[len("/api/"):]
        query = urllib.parse.parse_qs(parsed.query)
        ok = rota_api(self, method, api_path, query)
        if not ok:
            enviar_json(self, {"erro": "rota nao encontrada"}, 404)
        return True

    def do_GET(self):
        if self._tratar_api("GET"):
            return
        super().do_GET()

    def do_POST(self):
        if self._tratar_api("POST"):
            return
        self.send_error(404, "Rota nao encontrada")

    def do_PUT(self):
        if self._tratar_api("PUT"):
            return
        self.send_error(404, "Rota nao encontrada")

    def do_DELETE(self):
        if self._tratar_api("DELETE"):
            return
        self.send_error(404, "Rota nao encontrada")

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def main():
    db.init_db()
    db.seed_if_empty()
    # garante status inicial
    sf = BASE_DIR / "dashboard" / "status-agentes.json"
    if not sf.exists():
        inicial = {
            "atualizadoEm": db.agora_br(),
            "ultimoEvento": "Servidor local iniciado",
            "agentes": {
                "coordenador": {"status": "esperando", "detalhe": "Aguardando proximo pedido"},
                "planejador": {"status": "esperando", "detalhe": "Aguardando demanda de aula"},
                "mensageiro": {"status": "esperando", "detalhe": "Aguardando envio ou lembrete"},
                "psicologa": {"status": "esperando", "detalhe": "Disponivel para cuidar da sua saude mental e bem-estar"},
                "psicologo_alunos": {"status": "esperando", "detalhe": "Disponivel para adaptacoes e diagnostico dos alunos"},
            },
            "historico": ["Servidor local pronto."],
        }
        sf.write_text(json.dumps(inicial, ensure_ascii=False, indent=2), encoding="utf-8")
    chat_file = BASE_DIR / "dashboard" / "psicologa-chat.json"
    if not chat_file.exists():
        chat_inicial = {
            "atualizadoEm": db.agora_br(),
            "mensagens": [{
                "autor": "psicologa",
                "texto": "Ola, professor! Este cantinho e dedicado exclusivamente a sua saude mental, escuta e bem-estar. Pode desabafar, respirar, se permitir sentir. Este espaco e so seu. (Lembrete: nao substitui psicoterapia profissional - CVV 188 em crises.)",
                "data": db.agora_br(),
            }],
        }
        chat_file.write_text(json.dumps(chat_inicial, ensure_ascii=False, indent=2), encoding="utf-8")

    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}/escolinha_de_bolso_p_gina_principal.html"
    print("=" * 60)
    print("  Sala de Aula de Bolso - Servidor Local (backend)")
    print(f"  Abra no navegador: {url}")
    print(f"  API REST: http://{HOST}:{PORT}/api/health")
    print("  Deixe esta janela aberta enquanto usar o painel.")
    print("  Para encerrar, feche esta janela ou aperte Ctrl+C.")
    print("=" * 60)
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")


if __name__ == "__main__":
    main()