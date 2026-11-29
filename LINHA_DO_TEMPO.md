# Linha do Tempo — Sala de Aula de Bolso (História)

Registro cronológico dos marcos do projeto. Atualize sempre que uma etapa for concluída ou uma decisão importante for tomada.

## 2026-11-28 — Início no Antigravity
- Estrutura de pastas criada (`conhecimento/`, `dashboard/`, `scripts/`, `revisao/`).
- Arquivos de conhecimento: `perfil.md`, `turmas.md`, `horario.md`, `correcoes.md`.
- Blueprint dos agentes em `conhecimento/escritorio-agentes-professor.md` (Coordenador, Planejador, Mensageiro, Psicólogo escolar (apoio), etc.).
- Escritório 3D (`dashboard/escola-3d.html`) com 4 personagens e polling de status.
- Painel de aulas/dúvidas (`dashboard/sala_de_aula_de_bolso_hist_ria.html`) com dados de exemplo.
- Servidor local legado (`scripts/servidor_sala_3d.py`) com API `/api/psicologa` e chat.
- **Correção registrada:** Psicóloga é exclusivamente para saúde mental/bem-estar do professor (não manejo de sala). Em crise, orientar CVV 188.

## 2026-11-29 — Migração para OpenCode + Backend + GitHub
- Repositório conectado ao GitHub (público): https://github.com/LucasRzcruz/escolinha-de-bolso
- Merge da versão remota (Antigravity) com a local; conflitos resolvidos preferindo a versão mais nova.
- .gitignore protege `data/` (banco com nomes reais) e `__pycache__`.

## 2026-11-29 — Migração para OpenCode + Backend
- Migração do projeto do Antigravity para OpenCode (quota do Antigravity esgotada).
- Diagnóstico completo do projeto e identificação de inconsistências (agentes diferentes por tela, Psicóloga desalinhada na main, dados mock duplicados, regras de dados contraditórias).
- **Backend local criado** (`backend/`): `database.py` (SQLite em `data/escolinha.db`) + `server.py` (HTTP + API REST) usando apenas biblioteca padrão do Python.
- Tabelas: `turmas`, `alunos`, `horarios`, `aulas`, `notas` (com seed mock).
- API REST: `/api/health`, `/api/turmas`, `/api/alunos`, `/api/horarios`, `/api/aulas`, `/api/notas`, `/api/status-agentes`, `/api/psicologa`.
- `Abrir_Servidor.bat` para rodar com dois cliques (localhost:8765).
- `.gitignore` criado (protege `data/` com nomes reais).
- **Regras atualizadas:** permitido usar nomes reais de alunos e diagnósticos/adaptações no banco local (LGPD com cuidado). Adicionado o agente **"Psicólogo escolar (alunos)"** (diagnóstico/adaptação) ao blueprint.
- Status dos agentes atualizado para incluir `psicologo_alunos`.
- README atualizado com instruções de execução do backend.

## Próximos marcos (a registrar quando concluídos)
- [ ] Tela de cadastro (HTML) consumindo a API.
- [ ] Adicionar 5º agente (Psicólogo escolar dos alunos) no escritório 3D.
- [ ] Conectar a página principal à API e aos outros HTMLs.
- [ ] Corrigir a Psicóloga na página principal (só bem-estar do professor).
- [ ] Gerar relatório diário como arquivo (sem envio).
- [ ] Ler calendário real (planilha local).
- [ ] Criar 1ª aula de teste real e validar.
- [ ] Testar envio de e-mail para o próprio professor.
- [ ] Adicionar pedagogo e historiador (após aprovação).
- [ ] Testar notas/reforço com dados inventados; depois com dados reais (códigos).

## Formato de novas entradas
```
## AAAA-MM-DD — Título curto
- O que foi feito / decidido.
- Arquivos afetados.
- Observações / correções.
```