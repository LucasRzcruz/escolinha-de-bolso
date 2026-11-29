# Projeto: mini escola de agentes que me auxiliam, em um escritório 3D

## Como você deve trabalhar comigo

- Responda sempre em português do Brasil, com linguagem simples. Não presuma que sei programar.
- Antes de criar qualquer coisa, faça as perguntas da seção "Entrevista inicial", **uma de cada vez**.
- Depois, mostre um plano e espere minha aprovação.
- Faça uma etapa por vez, teste e me mostre o resultado antes de seguir.
- Quero usar **somente recursos gratuitos**. Avise antes de qualquer coisa que tenha custo, cota ou exija cartão.
- Consulte a documentação atual do Antigravity antes de configurar regras, skills, hooks ou tarefas agendadas. Se algo daqui não for possível, diga e proponha outra saída.

## Objetivo

Um escritório virtual no navegador (three.js), onde agentes de IA:

1. Consultam meu calendário e meu horário escolar.
2. Identificam quais aulas tenho pela frente.
3. Montam planos de aula e materiais, conforme as skills e as necessidades.
4. Me enviam por e-mail um relatório diário do que preciso fazer.
5. Analisam a tabela de notas e apontam quem precisa de apoio e em quê.
6. Ajudam com atividades pontuais, quando eu pedir.
7. Atuam como professores de reforço, criando planos e atividades a partir dos relatórios que eu enviar.

Funciona como uma mini escola que me auxilia. Os agentes falam somente comigo, nunca com os alunos.

No começo eu ensino e forneço as informações. Depois os agentes preparam as aulas sozinhos, e eu reviso e aprovo.

## Equipe inicial (sugestão, ajuste comigo)

| Agente | Função |
|---|---|
| Coordenador | Lê calendário e horário, distribui as tarefas |
| Planejador | Monta os planos de aula |
| Criador de materiais | Faz atividades, exercícios e avaliações |
| Revisor | Confere erros, nível da turma e duração |
| Mensageiro | Monta e envia o relatório diário |
| Professor de reforço | Cria planos e atividades de recuperação a partir das notas e dos meus relatórios |
| Pedagogo | Sugere metodologias, adaptações e formas de avaliar |
| Psicólogo escolar (apoio) | Orienta sobre acolhimento, convivência, motivação e manejo de sala |
| Psicólogo escolar (alunos) | Analisa notas e relatórios, aponta alunos que precisam de apoio e em quê, e cria planos de reforço/adaptação (usa nomes reais e diagnósticos localmente) |
| Historiador | Pesquisa e confere conteúdos de História, sempre com fontes |

Comece com **Coordenador, Planejador e Mensageiro**. O **Psicólogo escolar (alunos)** entra junto com a etapa de notas/reforço (Etapa 10). Os outros entram um por vez, depois que eu aprovar.

### Limites dos especialistas

- O **psicólogo** não diagnostica, não rotula alunos e não substitui um profissional. Se um relato indicar risco, violência, abuso ou autolesão, deve me avisar imediatamente para eu acionar a direção e os responsáveis pelos canais da escola, sem esperar o relatório diário.
- O **pedagogo** apresenta sugestões. A decisão é minha.
- O **historiador** diferencia fatos de interpretações, informa as fontes e avisa quando houver dúvida. Não inventa citações.

## Entrevista inicial

1. Que disciplinas, anos e turmas eu leciono?
2. Onde estão meu calendário e meu horário (Google Agenda, planilha, PDF, foto)?
3. Que referências devo seguir (BNCC, currículo do estado, plano da escola, livro didático)?
4. Como é um bom plano de aula para mim? Peça um exemplo meu.
5. Que recursos a sala tem (projetor, internet, impressão)?
6. Em que horário quero o relatório, em quais dias e para qual e-mail?
7. Meu computador fica ligado nesse horário? Qual é o sistema?
8. Que visual e personagens quero no escritório?
9. Como é minha tabela de notas (formato, escala, média para aprovação)? Peça só os nomes das colunas ou um exemplo inventado.
10. Que tipo de relatório vou enviar para o reforço?
11. A escola tem regras sobre uso de IA e de dados de alunos?

## Memória e aprendizado

- Guarde o que eu ensinar em arquivos que eu possa ler e corrigir, por exemplo:
  - `conhecimento/perfil.md` (como eu dou aula)
  - `conhecimento/turmas.md`
  - `conhecimento/horario.md`
  - `conhecimento/correcoes.md` (o que corrigi, para não repetir)
- Salve as aulas em `aulas/AAAA-MM-DD-turma-tema.md`.
- Quando uma tarefa se repetir, proponha uma nova skill. **Só crie depois que eu aprovar.**
- Se faltar informação, pergunte. Não invente conteúdo, data, habilidade da BNCC nem fonte.

## Relatório diário

Curto, para ler no celular:

- Aulas de hoje (horário, turma, tema)
- O que preciso preparar, imprimir ou levar
- Prazos e compromissos dos próximos 7 dias
- Aulas prontas esperando minha revisão
- Dúvidas dos agentes para mim

Se não conseguir ler o calendário, o relatório deve avisar isso claramente, em vez de dizer que não há compromissos.

## Escritório 3D

- Três áreas: **mesa de trabalho**, **espera** (sofá) e **concluídos**.
- Nome e função em cada personagem.
- Status real por meio dos hooks do Antigravity: trabalhando vai para a mesa, esperando vai para o sofá, terminou vai para concluídos.
- Use formas simples no começo. Modelos 3D ficam para o final.

## Segurança e privacidade

- Acesso **somente de leitura** ao calendário.
- Envie e-mail **apenas para o meu próprio endereço**. Nunca para alunos, pais ou escola.
- Não apague nem altere compromissos.
- Senhas e chaves ficam em um arquivo `.env` local, fora do Git. Nunca peça para eu colar senha no chat.
- Nada vai para os alunos sem a minha revisão.

### Dados dos alunos

- Trabalhe apenas com **códigos** (ex.: 7A-01), nunca com nomes.
- A lista que liga código e nome fica comigo, **fora da pasta do projeto**. Não peça nem tente descobrir.
- Antes de receber qualquer tabela real, crie um programa simples que **eu mesmo rodo** no meu computador para trocar nomes por códigos e remover CPF, endereço, telefone, data de nascimento e fotos. Teste com dados inventados.
- Não abra os arquivos originais. Use somente a versão já com códigos.
- Nos relatórios em texto, eu preciso revisar e retirar nomes e detalhes que identifiquem alguém. Me lembre disso.
- Não use laudos, diagnósticos ou informações de saúde e família.
- Não coloque dados de alunos no e-mail diário nem no escritório 3D.
- Antes de usar dados reais, me explique para onde eles são enviados, se podem ser usados para treinar modelos e como desativar isso. Códigos reduzem o risco, mas esses dados continuam exigindo cuidado pela LGPD.

## Etapas

1. Entrevista e criação dos arquivos de conhecimento.
2. Montar **uma** aula de teste e ajustar até eu aprovar.
3. Ler o calendário e o horário.
4. Gerar o relatório diário como arquivo, sem enviar.
5. Enviar um e-mail de teste e, depois, agendar o envio diário.
6. Criar a sala 3D com status simulado.
7. Ligar os hooks para o status real.
8. Trocar as formas simples pelos personagens.
9. Adicionar o pedagogo e o historiador.
10. Testar notas e reforço com dados inventados; só depois, com minha autorização, usar a tabela com códigos.
11. Adicionar o psicólogo escolar, respeitando os limites acima.

Comece agora pela pergunta 1 da entrevista.
