# Resultados em detalhe

Complemento da seção [Resultados](../../README.md#resultados) do README. Os termos em maiúsculas, como Contrato Observável, estão no [glossário](../../GLOSSARY.md).

## Achados por severidade

| Projeto | Relatório | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1. `code-smells-project` | [`audit-project-1.md`](../../reports/audit-project-1.md) | 5 | 10 | 11 | 3 | 29 |
| 2. `ecommerce-api-legacy` | [`audit-project-2.md`](../../reports/audit-project-2.md) | 4 | 7 | 3 | 3 | 17 |
| 3. `task-manager-api` | [`audit-project-3.md`](../../reports/audit-project-3.md) | 4 | 5 | 10 | 3 | 22 |

Os relatórios estão como a skill os imprimiu, com erros ou falhas de conteúdo conhecidos. O do projeto 1 traz uma frase de dúvida, que o template manda evitar ([checklist](../evidencias/code-smells-project-checklist.md)), e uma afirmação errada: diz que nove dos comandos SQL não são exploráveis, e pelo menos dois são. A Fase 3 corrigiu os dois. O detalhe está no diário ([projeto 1](../diario-da-skill.md#afirmação-errada-do-relatório), [projeto 2](../diario-da-skill.md#duas-falhas-do-relatório), [projeto 3](../diario-da-skill.md#erros-encontrados-no-relatório)). Antes do "y", pediram-se ajustes nas recomendações; os relatórios salvos são os originais.

**Credenciais no código:** são CRITICAL no exemplo do enunciado e entram em itens CRITICAL da análise manual ([1.3, 2.2 e 3.2](analise-manual.md)), mas saíram como HIGH nos três relatórios. A skill só usa CRITICAL quando o valor assina tokens ou abre um serviço real, e cada relatório explica que não viu isso no código. As exposições de senhas dos usuários têm achados CRITICAL próprios.

Cada execução pausou com `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`, sem arquivos alterados. Pediu-se um ajuste, a skill perguntou de novo e recebeu o "y": [projeto 1](../evidencias/code-smells-project-confirmacao.md), [projeto 2](../evidencias/ecommerce-api-legacy-confirmacao.md), [projeto 3](../evidencias/task-manager-api-confirmacao.md).

## Comportamento nas diferentes stacks

| | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Ponto de partida | 4 arquivos com camadas misturadas | classe única | pastas com camadas aparentes |
| O que a Fase 3 fez | criou `src/` por camada e domínio | dividiu a classe em camadas e um serviço de pagamento simulado | evoluiu a estrutura e removeu `services/` e código morto |
| O que foi mantido | `python app.py`, `sqlite3` sem ORM | `npm start`, Express 4, `sqlite3` sem ORM | `python app.py`, SQLAlchemy, `models/`, `routes/` |
| Dependências | `flask` 3.1.3, `flask-cors` 6.0.5 | `sqlite3` 6 e Node 22 ou mais recente | `flask` 3.1.3, `flask-cors` 6.0.5, `python-dotenv` 1.2.4; saíram `marshmallow` e `requests` |
| Comparação da conferência | 46 requisições, 19 endpoints | 67 sequências: 36 iguais, 31 diferentes | 1.334 casos: 928 iguais, 406 diferentes |

Os números da comparação são da conferência feita depois, fora da skill. A skill informou outras: 262 requisições no projeto 1 (140 iguais), 91 no projeto 2 (53 iguais) e 341 no projeto 3; elas não foram repetidas.

Observações:

- **Permissões afetam a auditoria.** No projeto 1, a primeira rodada teve a busca na web negada, e o relatório saiu sem as versões vulneráveis, sem avisar. No projeto 2, a consulta por `curl` foi negada, o achado de dependências ficou incompleto e o relatório não avisa.
- **O projeto 1 teve duas rodadas.** A primeira, com a 0.6.7, deixava descobrir senhas pela rota de SQL e não foi entregue.
- **No projeto 2,** a Fase 3 foi interrompida pelo limite de uso, antes de alterar arquivos, e retomada na mesma sessão.
- **Os resultados variam** entre execuções iguais.

Detalhe no diário: [projeto 1](../diario-da-skill.md#projeto-1-code-smells-project-2026-12-25), [projeto 2](../diario-da-skill.md#projeto-2-ecommerce-api-legacy-2026-12-25), [projeto 3](../diario-da-skill.md#projeto-3-task-manager-api-2026-12-25).

## Anti-patterns restantes

A skill informou `Remaining: 0` nos três. A conferência não confirma "zero" como resultado final:

| Projeto | Segundo a skill | O que a conferência encontrou |
|---|---|---|
| 1 | 0 de 29 | o diário não reclassifica achado como restante, mas registra uma entrada que a validação não barra (total infinito) e a Produção que inicia sem `ADMIN_TOKEN` |
| 2 | 0 de 17 | **validação de entrada corrigida em parte:** senha de tipo inválido nem sempre devolve 400 |
| 3 | 0 de 22 | **validação de entrada corrigida em parte:** `name: NaN` ainda dá 500 |

## Exceções ao Contrato Observável

Na Execução Local, as mudanças abaixo são propositais ou foram aceitas, salvo as duas falhas indicadas no projeto 1. As listas resumem; o detalhe está no diário e nas saídas da Fase 3.

**Projeto 1** ([saída](../evidencias/code-smells-project-fase3.md), [diário](../diario-da-skill.md#como-a-skill-se-comportou-em-pythonflask)):

- Senhas, segredos e texto interno de erros saem das respostas; o login ganha `token`; o `ambiente` do `/health` mostra o modo real.
- Pedido com usuário inexistente, quantidade zero ou negativa, ou produto repetido acima do estoque: de 201 para 400. Status de pedido inexistente: de 200 para 404.
- `preco_max=0` filtra; o faturamento ignora cancelados; produto excluído fica inativo e mantém o nome nos pedidos antigos.
- Entrada inválida: 400 (ou 415 com `Content-Type` errado), onde antes havia 200, 201 ou 500.
- `/admin/query` passa a recusar escrita.
- **Falhas, e não mudanças propositais** ([limites](#pendências-falhas-e-limites)): ID acima de cerca de 1,8 × 10³⁰⁸ no endereço, com até 4.300 dígitos, vai de 404 ou 200 para 500; em `/admin/query`, algumas leituras por `PRAGMA`, como `PRAGMA user_version`, vão de 200 para 400.

**Projeto 2** ([diário](../diario-da-skill.md#o-que-foi-medido)):

- Entrada que derrubava o processo responde 400. Alguns casos que davam 200 ou 404, ou `Pagamento recusado`, mudam de status ou de mensagem.
- Pagamento recusado não grava mais nada. Antes, um comprador novo ficava cadastrado, sem matrícula.
- A exclusão de usuário apaga matrículas e pagamentos, que saem da receita, e a mensagem mudou. Usuário inexistente continua 200.
- Falhas de banco antes ignoradas respondem 500; páginas de erro sem stack trace; ordem do relatório fixa.

**Projeto 3** ([diário](../diario-da-skill.md#o-que-foi-medido-1)):

- O campo `password` sai; o `token` passa a ser assinado e vale 24 horas.
- Entradas que davam 500 respondem 400 ou 404. Nome ou título em branco, prioridade fracionada e lista no lugar do objeto passam a ser recusados.
- `user_id` ou `category_id` igual a `""`, `0` ou `false` passa de 200 ou 201 para 404. **Para deixar a task sem responsável ou categoria, envie `null`.**
- `tasks_completed_last_7_days` conta pela data de conclusão.
- O texto do erro de JSON malformado é o genérico do Flask; o preflight de rede privada passa a responder `false`.

**Fora da Execução Local:** um servidor WSGI do projeto 3 precisa de `app:create_app()`, porque `app:app` deixou de existir.

## Pendências, falhas e limites

**Pendências:** a skill não declarou nenhuma nas três saídas. O que a conferência encontrou depois está abaixo, com o motivo de ter ficado.

| Projeto | Falha ou limite | Situação e motivo |
|---|---|---|
| 1 | Com `APP_ENV=production` e sem `ADMIN_TOKEN`, a aplicação inicia; `/admin/*` responde 403. Contraria o glossário e a regra da skill | [aceito](../diario-da-skill.md#divergência-aceita-pelo-responsável-produção-sem-admin_token); causa provável: o texto de um ajuste pedido antes do "y" |
| 1 | Preço `1e308` com quantidade 50 responde 201 com total `Infinity`, e listagens passam a devolver JSON inválido | [aceito](../diario-da-skill.md#limites-conhecidos-do-resultado), sem mudança na skill |
| 1 | `/admin/query` não esconde senhas copiadas para outra tabela por fora da aplicação; resultado binário dá 500, como no original | aceito (mesma seção) |
| 1 | Senha antiga em texto puro, de um banco já existente, continua assim até o próximo login do usuário | exceção aceita, pedida em um [ajuste antes do "y"](../evidencias/code-smells-project-confirmacao.md): quem usa o sistema não perde o acesso |
| 1 | ID acima de cerca de 1,8 × 10³⁰⁸ no endereço, com até 4.300 dígitos, dá 500 em produtos, usuários e pedidos; o original dava 404 ou 200 | encontrado na [validação final](../diario-da-skill.md#validação-final-2026-12-25) e [aceito](../diario-da-skill.md#limites-aceitos-depois-da-validação), sem correção. Não expõe nem altera dados |
| 1 e 3 | O tempo de resposta do login permite descobrir se um e-mail tem conta | idem. É efeito do hash de senha, que só é calculado quando a conta existe |
| 1 | `ADMIN_TOKEN` com acento, enviado em UTF-8, é recusado (401, ou 403 em `/admin/*`) | idem; o gerador sugerido não produz esse caractere |
| 1 | `/admin/query` recusa com 400 algumas leituras por `PRAGMA` que o original aceitava | idem |
| 1 | JSON muito aninhado e busca `q` de 60 mil caracteres dão 500, como no original | idem |
| 3 | Em Produção, `flask run` com `FLASK_DEBUG=1` liga o depurador, embora o README da pasta diga "sempre desligado" | idem. Não acontece com `python app.py` |
| 1 e 3 | O README da pasta do projeto não avisa para trocar de banco ao passar para Produção | idem. Use os blocos de [Execução em detalhe](execucao.md), com [banco separado](#usuários-de-demonstração) |
| 2 | Senha de tipo inválido não devolve 400 em conta existente (nem `0` ou `false` em conta nova); dá para descobrir se um e-mail tem conta | [aceito](../diario-da-skill.md#senha-de-tipo-inválido-leitura-aceita-pelo-responsável): a skill preserva requisição que funcionava |
| 2 | Numa corrida entre checkout e exclusão, senha numérica pode ir para o log | [aceito](../diario-da-skill.md#limites-aceitos-depois-da-validação), sem correção ([detalhe](../diario-da-skill.md#outros-limites)) |
| 2 | `ADMIN_TOKEN` com espaço interno ou acento pode receber 403 | registrado; o gerador sugerido não produz esses caracteres |
| 3 | `name: NaN` dá 500 em usuários e categorias, como no original | [aceito](../diario-da-skill.md#falha-não-corrigida-aceita-pelo-usuário-name-nan), sem nova execução |
| 3 | JSON muito aninhado e busca `q` de 60 mil caracteres dão 500; token continua válido após troca de senha; primeira inicialização simultânea com banco vazio pode falhar; task com `status` nulo diverge nas contagens | [informados](../diario-da-skill.md#limites-a-informar-no-pull-request-não-aceitos-pelo-usuário) no projeto e [aceitos](../diario-da-skill.md#limites-aceitos-depois-da-validação) no final, menos o do `status` nulo, só informado |
| 3 | `APP_ENV` desconhecido impede a inicialização, diferente dos projetos 1 e 2 e da referência da skill | a skill [anunciou antes do "y"](../evidencias/task-manager-api-confirmacao.md) |
| 3 | Em Produção, o cadastro é público, e quem cria conta lê, altera e exclui qualquer task | decisão de acesso do projeto ([riscos](../diario-da-skill.md#riscos-para-produção)) |

Não há registro de teste com carga de produção nem em outros sistemas operacionais. Os projetos 1 e 3 foram testados também com `gunicorn`; para o projeto 2 não há registro de teste com outro servidor.

## Usuários de demonstração

As senhas dos usuários de demonstração continuam nos arquivos de carga inicial (`carga_inicial.py`, `seeds.js`, `seed.py`).

- **Por que ficam:** quem testa o projeto depende desses usuários, e o original já os criava. São uma exceção aceita, declarada pela skill.
- **Em Produção não são criados.** No projeto 3, o `seed.py` se recusa a rodar.
- **Não reutilize em Produção o banco da Execução Local.** Ele contém esses usuários, com senha conhecida. Nos projetos 1 e 3, quem repete o banco local em Produção deixa ativo um administrador de senha conhecida. Os comandos de [Execução em detalhe](execucao.md) usam um arquivo separado.

## Testes adicionais

Fora dos três projetos do desafio. Números de versões diferentes da skill, como indicado.

| Alvo | O que rodou | Resultado |
|---|---|---|
| Projeto de controle em PHP, com gabarito | três fases, até a 0.6.8 | 0.6.6: 18 de 18 problemas do gabarito encontrados e corrigidos (16 de 18 em leitura estrita). 0.6.8: 24 achados, 24 corrigidos segundo a skill, 13 de 13 verificações automáticas; sem comparação com o gabarito |
| Horalis, sistema de outro desafio do MBA | Fases 1 e 2, 0.6.0 | 28 achados (0 CRITICAL, 8 HIGH, 16 MEDIUM, 4 LOW); amostra de 12: 11 confirmados, 1 parcial, 0 falso |

Também houve auditorias, só Fases 1 e 2, em dois sistemas Laravel privados.
