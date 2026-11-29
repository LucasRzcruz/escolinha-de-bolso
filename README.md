# Sala de Aula de Bolso (História)

Estrutura inicial do projeto local para organização de aulas de História (Ensino Fundamental 2 e Ensino Médio), mantendo tudo simples, gratuito e rodando localmente no Windows.

## Estrutura de pastas

- `conhecimento/` — Regras, perfil docente, organização das turmas, horários e histórico de correções:
  - `perfil.md` — Diretrizes pedagógicas, privacidade e estilo de comunicação.
  - `turmas.md` — Organização dos projetos e contagem de aulas por bimestre.
  - `horario.md` — Regras para leitura da planilha/calendário local e envio pessoal futuro.
  - `correcoes.md` — Registro de ajustes para não repetir erros.
- `calendario/` — Local para salvar a planilha simples (`.csv` ou `.xlsx`) de horário e eventualidades escolares (usada sempre em modo **somente leitura**).
- `aulas/` — Planos de aula, projetos bimestrais e versões visuais/curtas adaptadas:
  - `fundamental_2/`
  - `ensino_medio/`
- `revisao/` — Rascunhos de planos e relatórios diários para revisão humana antes da sala de aula.
- `dashboard/` — Espaço reservado para o dashboard HTML visual (sem alterações nesta etapa).
- `scripts/` — Utilitários locais (ex.: `servidor_sala_3d.py` legado, `atualizar_status_agentes.py`).
- `backend/` — Backend local (Python, biblioteca padrão): `server.py` (servidor HTTP + API REST) e `database.py` (SQLite em `data/escolinha.db`). Serve também os arquivos estáticos.
- `data/` — Banco SQLite local (criado em runtime; não versionar).

## Como rodar o servidor local (backend)

- Dê dois cliques em `Abrir_Servidor.bat` (ou rode `python backend/server.py`).
- Abre automaticamente: `http://127.0.0.1:8765/escolinha_de_bolso_p_gina_principal.html`
- API REST: `http://127.0.0.1:8765/api/health`
- O banco SQLite é criado em `data/escolinha.db` na primeira execução, já com dados mock.
- Só acessível neste computador (localhost), por segurança/privacidade.

## Lembretes rápidos

- Usar sempre datas no formato `dd/mm/aaaa`.
- Nunca salvar nomes reais de alunos, laudos, diagnósticos ou dados sensíveis (usar códigos anônimos como `7A-01`).
- Não inventar datas, fontes históricas, códigos/habilidades da BNCC ou DCGO nem trechos de livros didáticos.
