# Linha do Tempo â€” Sala de Aula de Bolso (HistÃ³ria)

Registro cronolÃ³gico dos marcos do projeto. Atualize sempre que uma etapa for concluÃ­da ou uma decisÃ£o importante for tomada.

## 2026-11-28 â€” InÃ­cio no Antigravity
- Estrutura de pastas criada (`conhecimento/`, `dashboard/`, `scripts/`, `revisao/`).
- Arquivos de conhecimento: `perfil.md`, `turmas.md`, `horario.md`, `correcoes.md`.
- Blueprint dos agentes em `conhecimento/escritorio-agentes-professor.md` (Coordenador, Planejador, Mensageiro, PsicÃ³logo escolar (apoio), etc.).
- EscritÃ³rio 3D (`dashboard/escola-3d.html`) com 4 personagens e polling de status.
- Painel de aulas/dÃºvidas (`dashboard/sala_de_aula_de_bolso_hist_ria.html`) com dados de exemplo.
- Servidor local legado (`scripts/servidor_sala_3d.py`) com API `/api/psicologa` e chat.
- **CorreÃ§Ã£o registrada:** PsicÃ³loga Ã© exclusivamente para saÃºde mental/bem-estar do professor (nÃ£o manejo de sala). Em crise, orientar CVV 188.

## 2026-11-29 â€” MigraÃ§Ã£o para OpenCode + Backend + GitHub
- RepositÃ³rio conectado ao GitHub (pÃºblico): https://github.com/LucasRzcruz/escolinha-de-bolso
- Merge da versÃ£o remota (Antigravity) com a local; conflitos resolvidos preferindo a versÃ£o mais nova.
- .gitignore protege `data/` (banco com nomes reais) e `__pycache__`.

## 2026-11-29 â€” MigraÃ§Ã£o para OpenCode + Backend
- MigraÃ§Ã£o do projeto do Antigravity para OpenCode (quota do Antigravity esgotada).
- DiagnÃ³stico completo do projeto e identificaÃ§Ã£o de inconsistÃªncias (agentes diferentes por tela, PsicÃ³loga desalinhada na main, dados mock duplicados, regras de dados contraditÃ³rias).
- **Backend local criado** (`backend/`): `database.py` (SQLite em `data/escolinha.db`) + `server.py` (HTTP + API REST) usando apenas biblioteca padrÃ£o do Python.
- Tabelas: `turmas`, `alunos`, `horarios`, `aulas`, `notas` (com seed mock).
- API REST: `/api/health`, `/api/turmas`, `/api/alunos`, `/api/horarios`, `/api/aulas`, `/api/notas`, `/api/status-agentes`, `/api/psicologa`.
- `Abrir_Servidor.bat` para rodar com dois cliques (localhost:8765).
- `.gitignore` criado (protege `data/` com nomes reais).
- **Regras atualizadas:** permitido usar nomes reais de alunos e diagnÃ³sticos/adaptaÃ§Ãµes no banco local (LGPD com cuidado). Adicionado o agente **"PsicÃ³logo escolar (alunos)"** (diagnÃ³stico/adaptaÃ§Ã£o) ao blueprint.
- Status dos agentes atualizado para incluir `psicologo_alunos`.
- README atualizado com instruÃ§Ãµes de execuÃ§Ã£o do backend.

## DecisÃ£o futura registrada
- **OpenClaw** (assistente pessoal open-source): candidato a "cÃ©rebro dos agentes" no futuro, pela integraÃ§Ã£o com APIs, Google Agenda, Drive e WhatsApp. Por enquanto, mantÃ©m-se OpenCode + backend. Reavaliar quando as pendÃªncias atuais (tela de cadastro, memÃ³ria persistente, etc.) estiverem concluÃ­das.

## PrÃ³ximos marcos (a registrar quando concluÃ­dos)
- [ ] Tela de cadastro (HTML) consumindo a API.
- [ ] Adicionar 5Âº agente (PsicÃ³logo escolar dos alunos) no escritÃ³rio 3D.
- [ ] Conectar a pÃ¡gina principal Ã  API e aos outros HTMLs.
- [ ] Corrigir a PsicÃ³loga na pÃ¡gina principal (sÃ³ bem-estar do professor).
- [ ] Gerar relatÃ³rio diÃ¡rio como arquivo (sem envio).
- [ ] Ler calendÃ¡rio real (planilha local).
- [ ] Criar 1Âª aula de teste real e validar.
- [ ] Testar envio de e-mail para o prÃ³prio professor.
- [ ] Adicionar pedagogo e historiador (apÃ³s aprovaÃ§Ã£o).
- [ ] Testar notas/reforÃ§o com dados inventados; depois com dados reais (cÃ³digos).

## Formato de novas entradas
```
## AAAA-MM-DD â€” TÃ­tulo curto
- O que foi feito / decidido.
- Arquivos afetados.
- ObservaÃ§Ãµes / correÃ§Ãµes.
```





