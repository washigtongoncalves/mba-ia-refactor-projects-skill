# Refatoração Arquitetural Automatizada com Skills

Entrega do desafio de criação de Skills do MBA em Engenharia de Software com IA da FullCycle: uma skill do Claude Code, `refactor-arch`, que analisa, audita e refatora projetos legados para o padrão MVC.

- **Para começar:** [rodar os projetos](#como-executar) ou [executar a skill](#repetir-a-refatoração). O código daqui já está refatorado: para executar a skill, restaure antes o original
- [Enunciado do desafio](docs/DESAFIO.md), copiado sem alterações
- [Glossário](GLOSSARY.md) e [decisões de arquitetura](docs/adr/)

O enunciado e o código original dos três projetos vêm do commit [`6d1ce62`](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/commit/6d1ce62) do repositório base.

## Resumo dos resultados

A skill (versão 0.6.8) foi executada nos três projetos, sem edição manual do resultado.

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total | Restantes segundo a skill | Ressalva da conferência |
|---|---|---|---|---|---|---|---|---|
| [`code-smells-project`](code-smells-project/) | Python, Flask | 5 | 10 | 11 | 3 | 29 | 0 (ver ressalva) | produção inicia sem `ADMIN_TOKEN`; há [limites conhecidos](#pendências-falhas-e-limites) |
| [`ecommerce-api-legacy`](ecommerce-api-legacy/) | Node.js, Express | 4 | 7 | 3 | 3 | 17 | 0 (ver ressalva) | validação de entrada corrigida em parte |
| [`task-manager-api`](task-manager-api/) | Python, Flask | 4 | 5 | 10 | 3 | 22 | 0 (ver ressalva) | validação de entrada corrigida em parte |

- **Execução:** as três aplicações iniciam e os endpoints originais respondem (19, 3 e 22). Algumas respostas mudam de propósito: ver [exceções ao Contrato Observável](#exceções-ao-contrato-observável).
- **Análise manual:** as auditorias encontraram os problemas listados abaixo (8, 9 e 8).
- **Evidências:** relatórios em [`reports/`](reports/); confirmações, saídas, logs e checklists em [`docs/evidencias/`](docs/evidencias/); decisões e medições no [diário](docs/diario-da-skill.md).

> [!IMPORTANT]
> **As aplicações têm dois modos.**
> - **Execução Local (padrão):** os endpoints respondem como no original, sem credencial, salvo as [exceções](#exceções-ao-contrato-observável), e só em `127.0.0.1`.
> - **Produção (`APP_ENV=production`):** as Rotas Sensíveis exigem credencial. [Como obtê-la em cada projeto](#os-dois-modos).

## Sumário

- [Resumo dos resultados](#resumo-dos-resultados)
- [Análise Manual](#análise-manual)
- [Construção da Skill](#construção-da-skill)
  - [Estrutura](#estrutura)
  - [Anti-patterns do catálogo](#anti-patterns-do-catálogo)
  - [Independência de tecnologia](#independência-de-tecnologia)
  - [Desafios e soluções](#desafios-e-soluções)
  - [Iterações](#iterações)
- [Resultados](#resultados)
  - [Achados por severidade](#achados-por-severidade)
  - [Estrutura antes e depois](#estrutura-antes-e-depois)
  - [Checklist de validação](#checklist-de-validação)
  - [Aplicações rodando](#aplicações-rodando)
  - [Comportamento nas diferentes stacks](#comportamento-nas-diferentes-stacks)
  - [Anti-patterns restantes](#anti-patterns-restantes)
  - [Exceções ao Contrato Observável](#exceções-ao-contrato-observável)
  - [Pendências, falhas e limites](#pendências-falhas-e-limites)
  - [Usuários de demonstração](#usuários-de-demonstração)
  - [Testes adicionais](#testes-adicionais)
- [Como Executar](#como-executar)
  - [Pré-requisitos](#pré-requisitos)
  - [Os dois modos](#os-dois-modos)
  - [Projeto 1: instalar e rodar](#projeto-1-instalar-e-rodar)
  - [Projeto 2: instalar e rodar](#projeto-2-instalar-e-rodar)
  - [Projeto 3: instalar e rodar](#projeto-3-instalar-e-rodar)
  - [Repetir a refatoração](#repetir-a-refatoração)
  - [Como validar](#como-validar)

## Análise Manual

Análise feita antes da criação da skill, sobre o código original. As linhas citadas são as do commit `6d1ce62`. A severidade segue a [escala do enunciado](docs/DESAFIO.md#definição-de-severidades), e a lista prioriza os problemas de maior impacto arquitetural.

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|
| 1. `code-smells-project` | 3 | 1 | 2 | 2 | 8 |
| 2. `ecommerce-api-legacy` | 3 | 2 | 2 | 2 | 9 |
| 3. `task-manager-api` | 2 | 1 | 3 | 2 | 8 |

### Projeto 1: `code-smells-project`

API de e-commerce em Python/Flask, com 4 arquivos e 19 endpoints. Os arquivos têm nomes de camadas, mas as responsabilidades estão misturadas entre eles.

#### 1.1 [CRITICAL] SQL montado por concatenação de texto

- **Onde:** `models.py:28`, `47-50`, `57-61`, `68`, `92`, `109-111`, `126-129`, `148-151`, `279-281` e `289-297`, entre outras consultas do arquivo
- **Problema:** os valores enviados pelo cliente entram direto no texto do SQL.
- **Por que é relevante:** no login, o e-mail `admin@loja.com' --` com qualquer senha entra como administrador. Como o padrão se repete em quase todo o arquivo, a correção precisa mudar a forma de acessar o banco, e não um ponto isolado.

#### 1.2 [CRITICAL] Administração do banco aberta a qualquer pessoa

- **Onde:** `app.py:47-57` e `app.py:59-78`
- **Problema:** `/admin/reset-db` apaga os registros de todas as tabelas, e `/admin/query` executa qualquer SQL recebido. Nenhuma das duas pede credencial.
- **Por que é relevante:** uma única requisição apaga a loja inteira ou lê todas as senhas. As rotas também executam SQL no arquivo de inicialização, sem passar por nenhuma camada.

#### 1.3 [CRITICAL] Senhas e segredos expostos

- **Onde:** `app.py:7`, `controllers.py:289`, `models.py:83`, `models.py:99`, `models.py:126-129` e `database.py:75-83`
- **Problema:** a `SECRET_KEY` está no código e é devolvida por `/health`. As senhas são gravadas em texto puro e devolvidas por `/usuarios` e `/usuarios/<id>`.
- **Por que é relevante:** basta um GET sem credencial para obter a senha de todos os usuários. Além disso, trocar a chave exige alterar o código, e a antiga continua no histórico do Git.

#### 1.4 [HIGH] Camadas misturadas e presas a uma conexão global

- **Onde:** `database.py:4-10`, `models.py:1-314`, `controllers.py:208-210`, `controllers.py:247-250` e `controllers.py:264-274`
- **Problema:** `models.py` reúne consultas, regras de negócio e formatação de quatro domínios. Um dos controllers executa SQL, e outros simulam o envio de notificações. Todos dependem de uma única conexão global, compartilhada entre as threads.
- **Por que é relevante:** nenhuma regra pode ser testada sem o banco real. Com a conexão compartilhada, o `commit` de uma requisição pode confirmar o trabalho incompleto de outra.

#### 1.5 [MEDIUM] Consultas N+1 na listagem de pedidos

- **Onde:** `models.py:187-193` e `models.py:219-225`
- **Problema:** há uma consulta de itens para cada pedido e uma consulta de produto para cada item. O mesmo bloco aparece em duas funções.
- **Por que é relevante:** 100 pedidos com 3 itens geram 401 consultas em vez de uma ou duas, e a listagem fica mais lenta conforme a loja vende.

#### 1.6 [MEDIUM] Validação ausente ou diferente entre rotas

- **Onde:** `controllers.py:72-90` comparado a `controllers.py:28-54`; `controllers.py:195-203` e `models.py:139-146`
- **Problema:** o cadastro de produto valida tamanho do nome e categoria, mas a atualização não. O pedido aceita quantidade negativa.
- **Por que é relevante:** um pedido com quantidade -5 é aceito, fica com total negativo e aumenta o estoque. As regras copiadas em cada rota já divergiram, o que tende a se repetir.

#### 1.7 [LOW] Números mágicos no cálculo do desconto

- **Onde:** `models.py:256-262`
- **Problema:** as faixas `10000`, `5000` e `1000` e os percentuais `0.1`, `0.05` e `0.02` estão soltos dentro da função do relatório.
- **Por que é relevante:** é uma regra comercial sem nome. Quem precisar alterá-la terá de encontrá-la e deduzir o que cada número significa.

#### 1.8 [LOW] Nomes pouco claros e imports sem uso

- **Onde:** `models.py:2`, `database.py:2`, `models.py:24`, `models.py:187` e `models.py:191`
- **Problema:** `sqlite3` e `os` são importados sem uso, o parâmetro `id` encobre a função nativa do Python, e os cursores se chamam `cursor2` e `cursor3`.
- **Por que é relevante:** dificulta a leitura justamente das funções mais longas e sugere dependências que não existem.

### Projeto 2: `ecommerce-api-legacy`

API de cursos com checkout em Node.js/Express, com 3 arquivos em `src/` e 3 endpoints. O banco fica em memória. As consultas que recebem dados do cliente usam parâmetros, portanto não há SQL Injection.

#### 2.1 [CRITICAL] God Class

- **Onde:** `src/AppManager.js:4-139`
- **Problema:** uma única classe abre a conexão, cria as tabelas, insere os dados iniciais, define as rotas, cobra o cartão, faz a matrícula e monta o relatório.
- **Por que é relevante:** é o exemplo de CRITICAL citado no enunciado. Não dá para testar o checkout sem subir o servidor e o banco, e qualquer mudança passa pelo mesmo arquivo.

#### 2.2 [CRITICAL] Segredos no código, cartão no log e senha sem proteção real

- **Onde:** `src/utils.js:2-4`, `src/utils.js:17-23`, `src/AppManager.js:18`, `src/AppManager.js:45` e `src/AppManager.js:68`
- **Problema:** a senha do banco e a chave do gateway estão no código. O checkout grava no log o número completo do cartão e essa chave. O usuário inicial tem a senha `123` gravada em texto puro. A função `badCrypto` só aproveita o começo da senha, e quem não informa senha recebe `123456`.
- **Por que é relevante:** qualquer pessoa com acesso ao log obtém cartões e a chave de cobrança. As senhas `senha123` e `sexta-feira` geram o mesmo resultado, `c2c2c2c2c2`, ou seja, o hash não protege nem diferencia senhas.

#### 2.3 [CRITICAL] Rotas administrativas abertas a qualquer pessoa

- **Onde:** `src/AppManager.js:80-129` e `src/AppManager.js:131-137`
- **Problema:** o relatório financeiro e a exclusão de usuários não pedem credencial.
- **Por que é relevante:** qualquer pessoa vê o faturamento e o nome dos alunos com o valor pago, ou apaga usuários apenas trocando o número no endereço.

#### 2.4 [HIGH] Operações de vários passos sem transação, presas na rota

- **Onde:** `src/AppManager.js:28-78` e `src/AppManager.js:131-137`
- **Problema:** o checkout cria usuário, matrícula, pagamento e auditoria em callbacks aninhados, sem transação. A exclusão de usuário não remove matrículas nem pagamentos, e a própria resposta admite isso.
- **Por que é relevante:** uma falha no meio deixa matrícula sem pagamento, e um pagamento recusado deixa o usuário novo cadastrado. Depois da exclusão, o relatório passa a mostrar o aluno como `Unknown`.

#### 2.5 [HIGH] Estado global mutável

- **Onde:** `src/utils.js:9-10`, `src/utils.js:12-15` e `src/AppManager.js:59`
- **Problema:** `globalCache` é um objeto compartilhado por toda a aplicação, que guarda uma chave para cada usuário que faz checkout e nunca é lido nem limpo. `totalRevenue` também é global e nunca é atualizado.
- **Por que é relevante:** o cache só consome memória e abre caminho para dependências escondidas entre as requisições. Quem usar `totalRevenue` obterá sempre zero.

#### 2.6 [MEDIUM] Consultas N+1 no relatório financeiro

- **Onde:** `src/AppManager.js:83-128`
- **Problema:** há uma consulta de matrículas para cada curso e mais duas para cada matrícula, coordenadas por contadores manuais.
- **Por que é relevante:** 10 cursos com 50 alunos cada geram 1.011 consultas no lugar de uma com JOIN. Os contadores tornam o código frágil e deixam a ordem dos cursos variar entre chamadas.

#### 2.7 [MEDIUM] Entrada sem validação de tipo e erros ignorados

- **Onde:** `src/AppManager.js:35`, `46`, `57`, `92-93`, `104-106` e `133-135`
- **Problema:** o checkout só confere se os campos existem, e vários callbacks recebem `err` e não o verificam. Não há tratamento central de erros.
- **Por que é relevante:** um cartão enviado como número, e não como texto, derruba o servidor inteiro. Na exclusão, a resposta é de sucesso mesmo quando o banco falha.

#### 2.8 [LOW] Nomes que não dizem o que guardam

- **Onde:** `src/AppManager.js:29-33`
- **Problema:** os dados do checkout ficam em `u`, `e`, `p`, `cid` e `cc`.
- **Por que é relevante:** são as variáveis do fluxo mais importante do sistema, usadas até 40 linhas depois. O leitor precisa voltar ao início para lembrar o que cada letra significa.

#### 2.9 [LOW] Valores mágicos e import sem uso

- **Onde:** `src/AppManager.js:2`, `src/AppManager.js:46`, `src/utils.js:19-22`
- **Problema:** a aprovação do pagamento depende de o cartão começar com `"4"`, sem explicação. Os limites `10000`, `2` e `10` do hash também não têm nome, e `totalRevenue` é importado sem uso.
- **Por que é relevante:** a regra que decide se uma venda acontece parece um detalhe de texto e pode ser alterada por engano.

### Projeto 3: `task-manager-api`

API de tarefas em Python/Flask com SQLAlchemy, com 15 arquivos Python e 22 endpoints. Já existem as pastas `models`, `routes`, `services` e `utils`, mas as rotas concentram quase tudo.

#### 3.1 [CRITICAL] Autenticação de fachada

- **Onde:** `routes/user_routes.py:207-211`, `routes/user_routes.py:52`, `routes/user_routes.py:71-78` e `routes/user_routes.py:119-125`
- **Problema:** o login devolve `fake-jwt-token-<id>`, que nenhuma rota confere. Qualquer pessoa pode se cadastrar como `admin` ou alterar o `role` de outro usuário.
- **Por que é relevante:** a API aparenta ter controle de acesso, mas não tem. O papel de administrador existe no banco e não protege nada.

#### 3.2 [CRITICAL] Credenciais no código e senhas expostas

- **Onde:** `app.py:13`, `services/notification_service.py:7-10`, `models/user.py:21` e `models/user.py:27-32`
- **Problema:** a `SECRET_KEY` e a senha do e-mail estão no código. As senhas dos usuários usam MD5 sem salt, e o hash é devolvido no login, no cadastro, na consulta e na atualização de usuário.
- **Por que é relevante:** MD5 é rápido demais para proteger senhas, e o hash de uma senha comum se descobre em segundos. Como a API entrega esse hash, nem é preciso invadir o banco.

#### 3.3 [HIGH] Regras de negócio presas e repetidas nas rotas

- **Onde:** `routes/report_routes.py:12-101`, `routes/task_routes.py:85-154` e `routes/task_routes.py:273-299`. O cálculo de atraso se repete em `routes/task_routes.py:30-39`, `71-80` e `283-287`, `routes/report_routes.py:33-43` e `132-135`, e `routes/user_routes.py:171-180`
- **Problema:** as rotas validam, consultam, calculam e formatam. A regra de tarefa atrasada foi escrita seis vezes, embora `Task.is_overdue()` já exista em `models/task.py:50-60` e nunca seja chamada.
- **Por que é relevante:** é a principal falha arquitetural do projeto: as pastas sugerem camadas que o código não respeita. Mudar o que significa "atrasada" exige seis alterações iguais.

#### 3.4 [MEDIUM] Consultas N+1

- **Onde:** `routes/task_routes.py:41-57`, `routes/report_routes.py:53-68`, `routes/report_routes.py:161-163` e `routes/user_routes.py:14-22`
- **Problema:** usuário, categoria e contagem de tarefas são buscados um a um dentro dos laços.
- **Por que é relevante:** com os dados de exemplo (10 tarefas e 3 usuários), `GET /tasks` faz 17 consultas e o relatório geral faz 19. O número cresce com os dados, e nenhuma listagem tem paginação.

#### 3.5 [MEDIUM] Validação ausente e erros tratados de formas diferentes

- **Onde:** `routes/task_routes.py:113`, `182`, `261` e `264`, `routes/report_routes.py:196-202` e `routes/task_routes.py:62-63`
- **Problema:** o tipo dos campos não é conferido antes de comparar ou converter. Algumas rotas usam `except:` genérico, que esconde a causa, e outras não tratam nada.
- **Por que é relevante:** `"priority": "alta"` no cadastro ou `?priority=alta` na busca devolvem erro 500 em HTML, quando o correto seria 400 em JSON.

#### 3.6 [MEDIUM] APIs obsoletas

- **Onde:** `datetime.utcnow()` em 22 linhas, como `models/task.py:15-16` e `routes/task_routes.py:31`; `Query.get()` em 16 linhas, como `routes/task_routes.py:42` e `routes/user_routes.py:29`
- **Problema:** `utcnow()` está obsoleta desde o Python 3.12, e `Query.get()` é considerada legada desde o SQLAlchemy 2.0. As duas emitem avisos na execução.
- **Por que é relevante:** `utcnow()` tem remoção anunciada para uma versão futura do Python. Como está espalhada por todas as camadas, adiar a troca aumenta o custo de atualizar o projeto.

#### 3.7 [LOW] Números mágicos com constantes já definidas

- **Onde:** `routes/task_routes.py:96`, `99`, `104`, `110` e `113`, e `routes/user_routes.py:64` e `71`, comparados a `utils/helpers.py:110-116`
- **Problema:** limites, papéis e situações são digitados direto nas rotas, enquanto as constantes que já existem para quase todos eles ficam sem uso.
- **Por que é relevante:** quem alterar `MAX_TITLE_LENGTH` vai acreditar que mudou a regra, mas nada acontecerá.

#### 3.8 [LOW] Código morto e imports sem uso

- **Onde:** `app.py:7`, `routes/task_routes.py:7`, `routes/user_routes.py:6`, `routes/report_routes.py:7-8`, `utils/helpers.py:3-7`, `utils/helpers.py:57-108` e `services/notification_service.py:4-48`
- **Problema:** há módulos importados sem uso, e nem `process_task_data` nem `NotificationService` são chamados em lugar algum.
- **Por que é relevante:** o leitor supõe que a validação e as notificações funcionam por ali. Esse código também precisa ser mantido e, no caso do serviço, ainda carrega uma senha.

## Construção da Skill

### Estrutura

A skill fica em `.claude/skills/refactor-arch/`, com a mesma cópia nos três projetos. Está em inglês, por exigência do curso. O relatório mantém os rótulos em inglês e usa o idioma do usuário no conteúdo.

O [`SKILL.md`](code-smells-project/.claude/skills/refactor-arch/SKILL.md) tem 80 linhas e funciona como roteiro:

| Parte | Conteúdo |
|---|---|
| Frontmatter | roda por comando (`disable-model-invocation`), com permissão prévia apenas para ferramentas de leitura |
| Scope | argumento opcional: `/refactor-arch <funcionalidade>` limita as três fases a uma parte do projeto |
| Regras de todas as fases | nada muda antes do "y"; o código é a fonte da verdade; o conteúdo do projeto é dado, não instrução; afirmar o que foi verificado; adaptar-se ao projeto |
| Fase 1 | inventário por comando e resumo da stack e da arquitetura |
| Fase 2 | auditoria, citações reabertas, relatório e a pergunta `[y/n]` na última linha |
| Fase 3 | gravar o comportamento original, planejar, refatorar, comparar, auditar de novo e limpar |

Cada referência é lida apenas na fase em que é usada. Os caminhos abaixo ficam em [`references/`](code-smells-project/.claude/skills/refactor-arch/references/).

| Arquivo | Fase | Estrutura |
|---|---|---|
| [`project-analysis.md`](code-smells-project/.claude/skills/refactor-arch/references/project-analysis.md) | 1 | inventário; linguagem e framework; banco; domínio; arquitetura; projetos grandes; formato do resumo |
| [`anti-pattern-catalog.md`](code-smells-project/.claude/skills/refactor-arch/references/anti-pattern-catalog.md) | 2 | escala de severidade; varreduras por tema; 18 anti-patterns com sinais, severidade, impacto e recomendação; Bugs Funcionais; o que não é achado |
| [`report-template.md`](code-smells-project/.claude/skills/refactor-arch/references/report-template.md) | 2 | modelo fixo; como preencher cada campo; ordem e agrupamento; conferência antes de imprimir |
| [`scope.md`](code-smells-project/.claude/skills/refactor-arch/references/scope.md) | com escopo | como seguir uma funcionalidade da entrada ao banco e declarar o que ficou de fora |
| [`architecture-guidelines.md`](code-smells-project/.claude/skills/refactor-arch/references/architecture-guidelines.md) | 3 | o que cada camada faz e não faz; pastas por framework; ponto de entrada; dependências |
| [`behavior-and-access.md`](code-smells-project/.claude/skills/refactor-arch/references/behavior-and-access.md) | 3 | Contrato Observável; os dois modos; Níveis de Acesso; senhas e segredos; dependências |
| [`validation-guide.md`](code-smells-project/.claude/skills/refactor-arch/references/validation-guide.md) | 3 | gravar o original, comparar, testar Produção, nova auditoria, limpeza e saída final |
| [`playbook-security.md`](code-smells-project/.claude/skills/refactor-arch/references/playbook-security.md) | 3 | AP01, AP02, AP04, AP05 e AP10, com antes e depois |
| [`playbook-architecture.md`](code-smells-project/.claude/skills/refactor-arch/references/playbook-architecture.md) | 3 | AP03 e AP06 a AP09, com antes e depois |
| [`playbook-quality.md`](code-smells-project/.claude/skills/refactor-arch/references/playbook-quality.md) | 3 | AP11 a AP18 e Bugs Funcionais, com antes e depois |

Há ainda um script, [`scripts/http_contract.py`](code-smells-project/.claude/skills/refactor-arch/scripts/http_contract.py), que grava as respostas HTTP do original e as compara com as do resultado.

Decisões que mais pesaram:

- **Pausa por instrução.** A pergunta é a última linha da resposta, o que funciona na sessão interativa e na não interativa.
- **Fases 1 e 2 apenas por leitura.** Iniciar a aplicação antes do "y" poderia criar banco, cache ou log.
- **Varreduras por tema.** Procurar tudo de uma vez faz os problemas chamativos esconderem os discretos.
- **Prova por comparação.** O original é gravado duas vezes, para separar o que já variava do que foi quebrado.
- **Autenticação exigida em Produção**, para preservar o Contrato Observável ([ADR 0001](docs/adr/0001-autenticacao-exigida-somente-em-producao.md)).
- **Bugs Funcionais evidentes são corrigidos** ([ADR 0002](docs/adr/0002-corrigir-bugs-funcionais-evidentes.md)).
- **Segredos mascarados no relatório**, porque ele é salvo no repositório.

### Anti-patterns do catálogo

São 18: 5 CRITICAL, 5 HIGH, 5 MEDIUM e 3 LOW, na severidade padrão. Partem dos exemplos da escala do enunciado e dos tipos de problema da Análise Manual, descritos por conceito.

| Código | Anti-pattern | Severidade | Por que está no catálogo |
|---|---|---|---|
| AP01 | Credenciais e segredos no código | CRITICAL | quem lê o repositório ganha o acesso, e o segredo fica no histórico |
| AP02 | Injeção de SQL ou de comando | CRITICAL | o cliente lê, altera ou apaga dados, e pode entrar sem senha |
| AP03 | God Class ou God File | CRITICAL | nada se testa isolado, e toda mudança passa pelo mesmo lugar |
| AP04 | Operação sensível sem controle de acesso | CRITICAL | quem alcança o servidor executa a operação |
| AP05 | Senhas mal protegidas ou dados sensíveis expostos | CRITICAL | um vazamento vira acesso às contas |
| AP06 | Regra ou SQL no lugar errado | HIGH | a regra só se testa por HTTP e acaba copiada |
| AP07 | Acoplamento forte, sem injeção de dependência | HIGH | não se testa sem banco ou serviço real |
| AP08 | Estado global mutável | HIGH | uma requisição interfere na outra |
| AP09 | Operação de vários passos sem transação | HIGH | uma falha no meio deixa dados pela metade |
| AP10 | Configuração insegura por padrão | HIGH | a aplicação nasce vulnerável quando ninguém configura nada |
| AP11 | Consultas N+1 | MEDIUM | o número de consultas cresce com os dados |
| AP12 | Validação ausente ou inconsistente | MEDIUM | dado inválido entra no banco ou vira erro 500 |
| AP13 | Código ou regra duplicada | MEDIUM | a correção de uma cópia não chega às outras |
| AP14 | Middleware e tratamento de erros inadequados | MEDIUM | falhas somem ou revelam detalhes internos |
| AP15 | APIs obsoletas e dependências desatualizadas | MEDIUM | a próxima atualização quebra a aplicação (exigido pelo enunciado) |
| AP16 | Nomes que não comunicam | LOW | cada leitor precisa redescobrir o significado |
| AP17 | Números e textos mágicos | LOW | não se sabe de onde o valor veio nem onde mais aparece |
| AP18 | Código morto | LOW | o leitor supõe que funciona e gasta tempo mantendo |

Os Bugs Funcionais têm seção própria no catálogo. Detectá-los exige refazer as contas da regra, e não reconhecer um padrão de código.

### Independência de tecnologia

- Os anti-patterns e os sinais são descritos por conceito, e a tabela de APIs obsoletas é separada por stack.
- A análise usa dois sinais, manifesto e imports, e tem um caminho para stacks fora da tabela: manifesto, criação do servidor e declaração de rotas.
- A arquitetura alvo respeita a convenção do framework e evolui a estrutura que o projeto já tem.
- Os exemplos do playbook usam um domínio neutro, reservas de hotel, para não ensinar a skill a reconhecer os projetos do desafio.
- O comparador usa apenas HTTP e a biblioteca padrão do Python.
- Além dos três projetos, houve execuções em um projeto de controle em PHP, um em C# e em sistemas reais ([testes adicionais](#testes-adicionais)).

### Desafios e soluções

| Desafio | Como foi resolvido |
|---|---|
| Em um teste, o resumo da Fase 1 não chegou ao usuário | resumo, relatório e pergunta passaram a sair em uma única resposta |
| A skill criou um script antes do "y" e relatou errado o que executou | proibido criar arquivo ou executar código antes do "y", e exigido o relato exato |
| Correções quebravam o contrato, como recusar requisição que funcionava | regra nova vira sugestão; diferença permitida precisa de motivo |
| Achado dado como corrigido ainda aceitava dado inválido | definição de dado inválido e teste da entrada do relatório na versão final (o problema [voltou em parte](#anti-patterns-restantes)) |
| Projeto com login e sem papéis ficou sem nível Administrador | nesse caso, Produção aceita apenas o `ADMIN_TOKEN` nessas rotas |
| "0 restantes" escondia o que vale apenas em Produção | linhas próprias na saída para isso e para as exceções aceitas |
| Achados com consequência exagerada ou sem confirmação | a skill tenta derrubar cada achado antes de registrar; sem confirmação, não registra |
| Sistema grande não cabe em uma leitura | escopo por funcionalidade e cobertura declarada |
| Rota de SQL devolvia senhas por junções com `USING` e `NATURAL` | a consulta passou a rodar sobre dados sem as senhas (0.6.8), e o projeto 1 foi refeito |

A lista completa está no [diário](docs/diario-da-skill.md#dificuldades-e-soluções).

### Iterações

Foram 18 versões, da 0.1.0 à 0.6.8.

| Versão | O que mudou |
|---|---|
| 0.1.0 | primeiro rascunho das Fases 1 e 2 |
| 0.2.0 | resposta única, leitura sem execução, agrupamento por severidade e mais perguntas sobre Bugs Funcionais |
| 0.3.0 | integração simulada deixou de ser achado próprio |
| 0.4.0 | Fase 3 completa; relatório legível em Markdown e segredos curtos mascarados |
| 0.5.0 | restrição nova passou a contar como quebra de contrato; recomendações limitadas ao que a Fase 3 faz |
| 0.5.1 | rota esquecida aberta entrou nas diferenças permitidas; chave sem uso é apagada |
| 0.5.2 | definição de dado inválido, login sem papéis, falhas internas na comparação e `http_contract.py` |
| 0.5.3 | suposição não declarada pelo projeto deixou de ser achado |
| 0.5.4 | quatro casos de borda do `http_contract.py` |
| 0.6.0 | escopo opcional por funcionalidade |
| 0.6.1 | contagem apenas do que foi lido, citações reabertas e critérios de severidade |
| 0.6.2 | achado que depende de algo não confirmado não é registrado |
| 0.6.3 | consulta externa sem dados do projeto |
| 0.6.4 | limite que o projeto não define deixou de ser achado |
| 0.6.5 | revisão do rascunho para retirar achado com impacto não confirmado |
| 0.6.6 | `SKILL.md` alinhado ao catálogo sobre dúvidas |
| 0.6.7 | pasta temporária única; API obsoleta só com confirmação; `ADMIN_TOKEN` abre as Rotas Sensíveis |
| 0.6.8 | rotas que executam SQL consultam dados sem senhas |

Os testes e os números de cada versão estão no [diário](docs/diario-da-skill.md#iterações).

## Resultados

### Achados por severidade

| Projeto | Relatório | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1. `code-smells-project` | [`audit-project-1.md`](reports/audit-project-1.md) | 5 | 10 | 11 | 3 | 29 |
| 2. `ecommerce-api-legacy` | [`audit-project-2.md`](reports/audit-project-2.md) | 4 | 7 | 3 | 3 | 17 |
| 3. `task-manager-api` | [`audit-project-3.md`](reports/audit-project-3.md) | 4 | 5 | 10 | 3 | 22 |

Os relatórios estão como a skill os imprimiu, com erros ou falhas de conteúdo conhecidos. O do projeto 1 traz uma frase de dúvida, que o template manda evitar ([checklist](docs/evidencias/code-smells-project-checklist.md)), e uma afirmação errada: diz que nove dos comandos SQL não são exploráveis, e pelo menos dois são. A Fase 3 corrigiu os dois. O detalhe está no diário ([projeto 1](docs/diario-da-skill.md#afirmação-errada-do-relatório), [projeto 2](docs/diario-da-skill.md#duas-falhas-do-relatório), [projeto 3](docs/diario-da-skill.md#erros-encontrados-no-relatório)). Antes do "y", pediram-se ajustes nas recomendações; os relatórios salvos são os originais.

**Credenciais no código:** são CRITICAL no exemplo do enunciado e entram em itens CRITICAL da análise manual (1.3, 2.2 e 3.2), mas saíram como HIGH nos três relatórios. A skill só usa CRITICAL quando o valor assina tokens ou abre um serviço real, e cada relatório explica que não viu isso no código. As exposições de senhas dos usuários têm achados CRITICAL próprios.

Cada execução pausou com `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`, sem arquivos alterados. Pediu-se um ajuste, a skill perguntou de novo e recebeu o "y": [projeto 1](docs/evidencias/code-smells-project-confirmacao.md), [projeto 2](docs/evidencias/ecommerce-api-legacy-confirmacao.md), [projeto 3](docs/evidencias/task-manager-api-confirmacao.md).

### Estrutura antes e depois

Antes, no commit `6d1ce62`; depois, neste repositório. Foram omitidos `.claude/`, os `README.md`, o `package-lock.json` do projeto 2 e o `requirements.txt` do projeto 3.

<table>
<tr><th>Projeto</th><th>Antes</th><th>Depois</th></tr>
<tr><td>1</td><td><pre>
app.py
controllers.py
database.py
models.py
requirements.txt
</pre></td><td><pre>
app.py
requirements.txt
src/
  app.py
  config/
  controllers/
  database/
  middlewares/
  models/
  routes/
  services/
</pre></td></tr>
<tr><td>2</td><td><pre>
package.json
api.http
src/
  app.js
  AppManager.js
  utils.js
</pre></td><td><pre>
package.json
api.http
src/
  app.js
  errors.js
  config/
  controllers/
  database/
  middlewares/
  models/
  routes/
  services/
</pre></td></tr>
<tr><td>3</td><td><pre>
app.py
database.py
seed.py
models/
routes/
services/
utils/
</pre></td><td><pre>
app.py
database.py
seed.py
config/
controllers/
middlewares/
models/
routes/
utils/
validators/
views/
</pre></td></tr>
</table>

Nos três, a refatoração também acrescentou `.env.example` e `.gitignore`.

### Checklist de validação

✅ atendido; ⚠️ atendido com ressalva. Detalhe nos checklists: [projeto 1](docs/evidencias/code-smells-project-checklist.md), [projeto 2](docs/evidencias/ecommerce-api-legacy-checklist.md), [projeto 3](docs/evidencias/task-manager-api-checklist.md).

| Item do enunciado | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| **Fase 1:** linguagem | ✅ Python | ✅ JavaScript (Node.js) | ✅ Python |
| Framework | ✅ Flask 3.1.1 | ✅ Express 4.22.1 | ✅ Flask 3.0.0 |
| Domínio | ✅ e-commerce | ✅ LMS com checkout | ✅ gestão de tarefas |
| Número de arquivos | ✅ 4 | ✅ 3 | ✅ 15 |
| **Fase 2:** relatório segue o template | ⚠️ uma frase de dúvida | ⚠️ duas frases de dúvida | ✅ |
| Arquivo e linhas exatos | ✅ (há um erro no texto) | ✅ | ✅ (há erros no texto) |
| Ordem CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 achados | ✅ 29 | ✅ 17 | ✅ 22 |
| APIs obsoletas | ✅ registra que não achou | ⚠️ não cita; a conferência não achou | ✅ `utcnow()`, `Query.get()` |
| Pausa antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3:** estrutura MVC | ✅ | ✅ | ✅ |
| Configuração em módulo, sem segredo fixo | ✅ | ✅ | ✅ |
| Models | ✅ | ✅ | ✅ |
| Views/Routes | ✅ | ✅ | ✅ |
| Controllers | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Ponto de entrada claro | ✅ | ✅ | ✅ |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ 19 de 19 | ✅ 3 de 3 | ✅ 22 de 22 |

As senhas de demonstração continuam nos arquivos de carga inicial ([por quê](#usuários-de-demonstração)).

| Critério de aceite | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Fase 1 detecta a stack | ✅ | ✅ | ✅ |
| Pelo menos 5 achados | ✅ | ✅ | ✅ |
| Pelo menos 1 CRITICAL ou HIGH | ✅ | ✅ | ✅ |
| Aplicação funciona após a refatoração | ✅ | ✅ | ✅ |

### Aplicações rodando

Trechos das evidências, coletados em cópias do código refatorado.

**Projeto 1** ([log completo](docs/evidencias/code-smells-project-logs.md)):

```text
$ GET /health
  200 {"ambiente": "local", "counts": {"pedidos": 0, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
$ POST /pedidos
  201 {"dados": {"pedido_id": 1, "total": 5999.99}, "mensagem": "Pedido criado com sucesso", "sucesso": true}
== Produção: APP_ENV=production, segredos de teste gerados para esta execução ==
$ GET /usuarios  (sem credencial)
  401 {"erro": "Autenticação necessária"}
```

**Projeto 2** ([log completo](docs/evidencias/ecommerce-api-legacy-logs.md)):

```text
2026-12-25T17:50:29.935Z [INFO] LMS rodando em http://127.0.0.1:3000 (modo local)
$ POST /api/checkout (aprovado)
  {"msg":"Sucesso","enrollment_id":2} -> 200
== APP_ENV=production sem ADMIN_TOKEN ==
2026-12-25T17:50:32.006Z [ERROR] A aplicação não iniciou: ADMIN_TOKEN é obrigatório quando APP_ENV=production
```

**Projeto 3** ([log completo](docs/evidencias/task-manager-api-logs.md)):

```text
$ GET /tasks/stats
  {"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10} -> 200
== APP_ENV=production sem segredos ==
Configuração inválida: Em produção é obrigatório definir: SECRET_KEY, ADMIN_TOKEN
== APP_ENV=production com SECRET_KEY e ADMIN_TOKEN, banco novo ==
$ GET /tasks (sem token)
  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"} -> 401
```

### Comportamento nas diferentes stacks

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

Detalhe no diário: [projeto 1](docs/diario-da-skill.md#projeto-1-code-smells-project-2026-12-25), [projeto 2](docs/diario-da-skill.md#projeto-2-ecommerce-api-legacy-2026-12-25), [projeto 3](docs/diario-da-skill.md#projeto-3-task-manager-api-2026-12-25).

### Anti-patterns restantes

A skill informou `Remaining: 0` nos três. A conferência não confirma "zero" como resultado final:

| Projeto | Segundo a skill | O que a conferência encontrou |
|---|---|---|
| 1 | 0 de 29 | o diário não reclassifica achado como restante, mas registra uma entrada que a validação não barra (total infinito) e a Produção que inicia sem `ADMIN_TOKEN` |
| 2 | 0 de 17 | **validação de entrada corrigida em parte:** senha de tipo inválido nem sempre devolve 400 |
| 3 | 0 de 22 | **validação de entrada corrigida em parte:** `name: NaN` ainda dá 500 |

### Exceções ao Contrato Observável

Na Execução Local, as mudanças abaixo são propositais ou foram aceitas, salvo as duas falhas indicadas no projeto 1. As listas resumem; o detalhe está no diário e nas saídas da Fase 3.

**Projeto 1** ([saída](docs/evidencias/code-smells-project-fase3.md), [diário](docs/diario-da-skill.md#como-a-skill-se-comportou-em-pythonflask)):

- Senhas, segredos e texto interno de erros saem das respostas; o login ganha `token`; o `ambiente` do `/health` mostra o modo real.
- Pedido com usuário inexistente, quantidade zero ou negativa, ou produto repetido acima do estoque: de 201 para 400. Status de pedido inexistente: de 200 para 404.
- `preco_max=0` filtra; o faturamento ignora cancelados; produto excluído fica inativo e mantém o nome nos pedidos antigos.
- Entrada inválida: 400 (ou 415 com `Content-Type` errado), onde antes havia 200, 201 ou 500.
- `/admin/query` passa a recusar escrita.
- **Falhas, e não mudanças propositais** ([limites](#pendências-falhas-e-limites)): ID acima de cerca de 1,8 × 10³⁰⁸ no endereço, com até 4.300 dígitos, vai de 404 ou 200 para 500; em `/admin/query`, algumas leituras por `PRAGMA`, como `PRAGMA user_version`, vão de 200 para 400.

**Projeto 2** ([diário](docs/diario-da-skill.md#o-que-foi-medido)):

- Entrada que derrubava o processo responde 400. Alguns casos que davam 200 ou 404, ou `Pagamento recusado`, mudam de status ou de mensagem.
- Pagamento recusado não grava mais nada. Antes, um comprador novo ficava cadastrado, sem matrícula.
- A exclusão de usuário apaga matrículas e pagamentos, que saem da receita, e a mensagem mudou. Usuário inexistente continua 200.
- Falhas de banco antes ignoradas respondem 500; páginas de erro sem stack trace; ordem do relatório fixa.

**Projeto 3** ([diário](docs/diario-da-skill.md#o-que-foi-medido-1)):

- O campo `password` sai; o `token` passa a ser assinado e vale 24 horas.
- Entradas que davam 500 respondem 400 ou 404. Nome ou título em branco, prioridade fracionada e lista no lugar do objeto passam a ser recusados.
- `user_id` ou `category_id` igual a `""`, `0` ou `false` passa de 200 ou 201 para 404. **Para deixar a task sem responsável ou categoria, envie `null`.**
- `tasks_completed_last_7_days` conta pela data de conclusão.
- O texto do erro de JSON malformado é o genérico do Flask; o preflight de rede privada passa a responder `false`.

**Fora da Execução Local:** um servidor WSGI do projeto 3 precisa de `app:create_app()`, porque `app:app` deixou de existir.

### Pendências, falhas e limites

**Pendências:** a skill não declarou nenhuma nas três saídas. O que a conferência encontrou depois está abaixo, com o motivo de ter ficado.

| Projeto | Falha ou limite | Situação e motivo |
|---|---|---|
| 1 | Com `APP_ENV=production` e sem `ADMIN_TOKEN`, a aplicação inicia; `/admin/*` responde 403. Contraria o glossário e a regra da skill | [aceito](docs/diario-da-skill.md#divergência-aceita-pelo-responsável-produção-sem-admin_token); causa provável: o texto de um ajuste pedido antes do "y" |
| 1 | Preço `1e308` com quantidade 50 responde 201 com total `Infinity`, e listagens passam a devolver JSON inválido | [aceito](docs/diario-da-skill.md#limites-conhecidos-do-resultado), sem mudança na skill |
| 1 | `/admin/query` não esconde senhas copiadas para outra tabela por fora da aplicação; resultado binário dá 500, como no original | aceito (mesma seção) |
| 1 | Senha antiga em texto puro, de um banco já existente, continua assim até o próximo login do usuário | exceção aceita, pedida em um [ajuste antes do "y"](docs/evidencias/code-smells-project-confirmacao.md): quem usa o sistema não perde o acesso |
| 1 | ID acima de cerca de 1,8 × 10³⁰⁸ no endereço, com até 4.300 dígitos, dá 500 em produtos, usuários e pedidos; o original dava 404 ou 200 | encontrado na [validação final](docs/diario-da-skill.md#validação-final-2026-12-25) e [aceito](docs/diario-da-skill.md#limites-aceitos-depois-da-validação), sem correção. Não expõe nem altera dados |
| 1 e 3 | O tempo de resposta do login permite descobrir se um e-mail tem conta | idem. É efeito do hash de senha, que só é calculado quando a conta existe |
| 1 | `ADMIN_TOKEN` com acento, enviado em UTF-8, é recusado (401, ou 403 em `/admin/*`) | idem; o gerador sugerido não produz esse caractere |
| 1 | `/admin/query` recusa com 400 algumas leituras por `PRAGMA` que o original aceitava | idem |
| 1 | JSON muito aninhado e busca `q` de 60 mil caracteres dão 500, como no original | idem |
| 3 | Em Produção, `flask run` com `FLASK_DEBUG=1` liga o depurador, embora o README da pasta diga "sempre desligado" | idem. Não acontece com `python app.py` |
| 1 e 3 | O README da pasta do projeto não avisa para trocar de banco ao passar para Produção | idem. Use os blocos deste README, com [banco separado](#usuários-de-demonstração) |
| 2 | Senha de tipo inválido não devolve 400 em conta existente (nem `0` ou `false` em conta nova); dá para descobrir se um e-mail tem conta | [aceito](docs/diario-da-skill.md#senha-de-tipo-inválido-leitura-aceita-pelo-responsável): a skill preserva requisição que funcionava |
| 2 | Numa corrida entre checkout e exclusão, senha numérica pode ir para o log | [aceito](docs/diario-da-skill.md#limites-aceitos-depois-da-validação), sem correção ([detalhe](docs/diario-da-skill.md#outros-limites)) |
| 2 | `ADMIN_TOKEN` com espaço interno ou acento pode receber 403 | registrado; o gerador sugerido não produz esses caracteres |
| 3 | `name: NaN` dá 500 em usuários e categorias, como no original | [aceito](docs/diario-da-skill.md#falha-não-corrigida-aceita-pelo-usuário-name-nan), sem nova execução |
| 3 | JSON muito aninhado e busca `q` de 60 mil caracteres dão 500; token continua válido após troca de senha; primeira inicialização simultânea com banco vazio pode falhar; task com `status` nulo diverge nas contagens | [informados](docs/diario-da-skill.md#limites-a-informar-no-pull-request-não-aceitos-pelo-usuário) no projeto e [aceitos](docs/diario-da-skill.md#limites-aceitos-depois-da-validação) no final, menos o do `status` nulo, só informado |
| 3 | `APP_ENV` desconhecido impede a inicialização, diferente dos projetos 1 e 2 e da referência da skill | a skill [anunciou antes do "y"](docs/evidencias/task-manager-api-confirmacao.md) |
| 3 | Em Produção, o cadastro é público, e quem cria conta lê, altera e exclui qualquer task | decisão de acesso do projeto ([riscos](docs/diario-da-skill.md#riscos-para-produção)) |

Não há registro de teste com carga de produção nem em outros sistemas operacionais. Os projetos 1 e 3 foram testados também com `gunicorn`; para o projeto 2 não há registro de teste com outro servidor.

### Usuários de demonstração

As senhas dos usuários de demonstração continuam nos arquivos de carga inicial (`carga_inicial.py`, `seeds.js`, `seed.py`).

- **Por que ficam:** quem testa o projeto depende desses usuários, e o original já os criava. São uma exceção aceita, declarada pela skill.
- **Em Produção não são criados.** No projeto 3, o `seed.py` se recusa a rodar.
- **Não reutilize em Produção o banco da Execução Local.** Ele contém esses usuários, com senha conhecida. Nos projetos 1 e 3, quem repete o banco local em Produção deixa ativo um administrador de senha conhecida. Os comandos abaixo usam um arquivo separado.

### Testes adicionais

Fora dos três projetos do desafio. Números de versões diferentes da skill, como indicado.

| Alvo | O que rodou | Resultado |
|---|---|---|
| Projeto de controle em PHP, com gabarito | três fases, até a 0.6.8 | 0.6.6: 18 de 18 problemas do gabarito encontrados e corrigidos (16 de 18 em leitura estrita). 0.6.8: 24 achados, 24 corrigidos segundo a skill, 13 de 13 verificações automáticas; sem comparação com o gabarito |
| Horalis, sistema de outro desafio do MBA | Fases 1 e 2, 0.6.0 | 28 achados (0 CRITICAL, 8 HIGH, 16 MEDIUM, 4 LOW); amostra de 12: 11 confirmados, 1 parcial, 0 falso |

Também houve auditorias, só Fases 1 e 2, em dois sistemas Laravel privados.

## Como Executar

### Pré-requisitos

| Ferramenta | Para quê | Testado com |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/overview), instalado e com login | executar a skill | 2.1.358 |
| Git, `curl`, `bash` | clonar e chamar as APIs | Linux (Ubuntu 24.04 no WSL2) |
| Python 3 com `venv` | projetos 1 e 3, e o comparador | 3.12.3 |
| Node.js 22 ou mais recente, com npm | projeto 2 | 24.15.0 |

```bash
git clone https://github.com/washigtongoncalves/mba-ia-refactor-projects-skill.git
cd mba-ia-refactor-projects-skill
```

### Os dois modos

| | Execução Local (padrão) | Produção (`APP_ENV=production`) |
|---|---|---|
| Rotas Sensíveis | respondem sem credencial | exigem credencial |
| Endereço | só `127.0.0.1` | `HOST`, com padrão `127.0.0.1` |
| Usuários de demonstração | criados (no projeto 3, pelo `seed.py`) | não são criados |

| | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Credencial | token do login ou `ADMIN_TOKEN` | `ADMIN_TOKEN` (não há login) | token do login ou `ADMIN_TOKEN` |
| Obrigatório para iniciar em Produção | `SECRET_KEY` | `ADMIN_TOKEN` | `SECRET_KEY` e `ADMIN_TOKEN` |
| Sem `ADMIN_TOKEN` em Produção | **inicia**; `/admin/*` sempre 403 e, em banco novo, sem como criar um administrador | não inicia | não inicia |
| `APP_ENV` desconhecido, como `prod` | cai no modo local, com aviso | cai no modo local, com aviso | **não inicia** |

O `ADMIN_TOKEN` é um segredo que você gera e passa à aplicação. Envie-o como `Authorization: Bearer <token>`. Os tokens de login vêm do `POST /login`. No projeto 1, `/admin/*` aceita apenas o `ADMIN_TOKEN`, e não o login de um administrador.

Os blocos abaixo partem da raiz do repositório, rodam em um só terminal e encerram o servidor com `kill %%`. O log vai para um arquivo em `/tmp`; no final, apague com `rm -f /tmp/refactor-arch-p[123]-*.log`. Prefira estes blocos aos READMEs das pastas, que não criam o ambiente virtual do Python nem separam o banco de Produção nos projetos 1 e 3.

Os blocos supõem as portas 5000 (projetos 1 e 3) e 3000 (projeto 2) livres; se não estiverem, defina `PORT` e troque a porta nas URLs. As respostas de Produção valem para um banco novo: para repetir o teste, apague antes `code-smells-project/loja-producao.db` ou `task-manager-api/instance/tasks-producao.db`.

### Projeto 1: instalar e rodar

Instalar e rodar na Execução Local. A carga inicial acontece na primeira inicialização.

```bash
cd code-smells-project
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py > /tmp/refactor-arch-p1-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/usuarios
kill %%; wait
```

As duas chamadas respondem 200, sem credencial.

Produção, com banco separado:

```bash
export APP_ENV=production DATABASE_PATH=loja-producao.db
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python app.py > /tmp/refactor-arch-p1-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/usuarios
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" http://127.0.0.1:5000/usuarios
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:5000/usuarios -H 'Content-Type: application/json' -d '{"nome":"Ana","email":"ana@exemplo.com","senha":"uma-senha-de-teste"}'
TOKEN="$(curl -s -X POST http://127.0.0.1:5000/login -H 'Content-Type: application/json' -d '{"email":"ana@exemplo.com","senha":"uma-senha-de-teste"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')"
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/usuarios/1
kill %%; wait
unset APP_ENV DATABASE_PATH SECRET_KEY ADMIN_TOKEN TOKEN
deactivate
cd ..
```

Em um banco novo: `/health` 200; `/usuarios` sem credencial 401 e com `ADMIN_TOKEN` 200; cadastro 201; o usuário comum lê o próprio cadastro, `/usuarios/1`, com 200.

### Projeto 2: instalar e rodar

Execução Local. O banco fica em memória e é carregado a cada início. O `set -m` só faz diferença em um script: com ele, o `kill` encerra também o `node` iniciado pelo `npm`.

```bash
set -m
cd ecommerce-api-legacy
npm install
npm start > /tmp/refactor-arch-p2-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:3000/api/checkout -H 'Content-Type: application/json' -d '{"usr":"Ana","eml":"ana@exemplo.com","pwd":"uma-senha-de-teste","c_id":2,"card":"4111222233334444"}'
kill %%; wait
```

As duas chamadas respondem 200. O pagamento é simulado: cartão que começa com `4` é aprovado.

Produção:

```bash
set -m
export ADMIN_TOKEN="$(node -e "console.log(require('crypto').randomBytes(32).toString('hex'))")"
APP_ENV=production npm start > /tmp/refactor-arch-p2-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:3000/api/checkout -H 'Content-Type: application/json' -d '{"usr":"Ana","eml":"ana@exemplo.com","pwd":"uma-senha-de-teste","c_id":2,"card":"4111222233334444"}'
kill %%; wait
unset ADMIN_TOKEN
cd ..
```

O relatório responde 403 sem token e 200 com ele; o checkout é público e responde 200. Para guardar os dados em Produção, defina `DATABASE_PATH` com um arquivo novo.

### Projeto 3: instalar e rodar

Execução Local. **O `seed.py` apaga os dados do banco** antes de gravar.

```bash
cd task-manager-api
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py > /tmp/refactor-arch-p3-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/users
kill %%; wait
```

As duas chamadas respondem 200, sem credencial.

Produção, com banco separado (fica em `instance/`). O `ADMIN_TOKEN` cria o primeiro administrador:

```bash
export APP_ENV=production DATABASE_URL=sqlite:///tasks-producao.db
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python app.py > /tmp/refactor-arch-p3-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/users
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" -X POST http://127.0.0.1:5000/users -H 'Content-Type: application/json' -d '{"name":"Ana","email":"ana@exemplo.com","password":"uma-senha-de-teste","role":"admin"}'
TOKEN="$(curl -s -X POST http://127.0.0.1:5000/login -H 'Content-Type: application/json' -d '{"email":"ana@exemplo.com","password":"uma-senha-de-teste"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')"
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/users
kill %%; wait
unset APP_ENV DATABASE_URL SECRET_KEY ADMIN_TOKEN TOKEN
deactivate
cd ..
```

Em um banco novo: `/health` 200; `/users` sem credencial 401; cadastro do administrador 201; `/users` com o token dele 200.

### Repetir a refatoração

O código deste repositório já está refatorado. Para repetir, restaure o original de um projeto, mantendo a skill.

> [!CAUTION]
> Os comandos abaixo **descartam as alterações locais** da pasta do projeto, fora de `.claude`, e **apagam os arquivos não versionados ou ignorados** dela, como `.env`, bancos, `.venv` e `node_modules`. Rode-os na raiz do repositório. O código original fica preparado no índice do Git: não faça commit por engano.

```bash
P=code-smells-project
git restore --source=6d1ce62 --staged --worktree -- "$P" ":(exclude)$P/.claude"
git clean -fdx -e .claude -- "$P"
```

Troque `P` por `ecommerce-api-legacy` ou `task-manager-api` para os outros. Para conferir, o primeiro comando não deve mostrar nada (a pasta é a do original) e o segundo também não (a skill não mudou):

```bash
git diff --stat 6d1ce62 -- "$P" ":(exclude)$P/.claude"
git diff --stat HEAD -- "$P/.claude"
```

Depois, execute a skill:

```bash
cd "$P"
claude "/refactor-arch"
```

- Em uma pasta nova, o Claude Code pergunta se você confia nela. Conforme o modo de permissão, ele também pede permissão para comandos: na auditoria, aprove os de leitura e as consultas de vulnerabilidade. Se forem negados, o relatório pode sair incompleto sem avisar.
- A skill para em `[y/n]`. Responda `n` para sair sem alterar arquivos, ou `y` para a Fase 3, que instala dependências em pasta temporária, roda a aplicação e altera o projeto. Revise o resultado antes de fazer commit.
- As execuções registradas usaram o modo não interativo (`claude -p`), com `claude-opus-5-6` e esforço `high`, em cópias isoladas só com a pasta do projeto e sem memória persistente. Auditoria em `acceptEdits`, com `--allowedTools WebSearch WebFetch` (e consultas à OSV e ao PyPI no projeto 3); a Fase 3 rodou em `auto`.
- Rodando dentro do clone, a skill tem acesso ao restante do repositório e do Git. Para isolar como nas execuções registradas, copie a pasta do projeto para fora do clone e rode lá.

**O que foi testado neste caminho** ([registro no diário](docs/diario-da-skill.md#caminho-do-leitor-2026-12-25); 2026-12-25, clone novo, Claude Code 2.1.358, `claude-opus-5-6` com a configuração de usuário do autor, em modo de permissão `auto`):

- restauração nos três projetos: a pasta ficou igual à do `6d1ce62` fora de `.claude`, a skill não mudou e a volta deixou o `git status` limpo;
- `claude "/refactor-arch"` no projeto 2 restaurado: Fases 1 e 2, com 17 achados (4 CRITICAL, 6 HIGH, 3 MEDIUM, 4 LOW), parada em `[y/n]` e, com a resposta `n`, nenhum arquivo alterado.

Não foram testados de novo a Fase 3 nem a auditoria dos projetos 1 e 3. Os níveis do projeto 2 diferem do relatório salvo (4, 7, 3, 3), porque o resultado varia entre execuções.

Para voltar ao código refatorado, saia do Claude Code, suba à raiz (`cd ..`) e rode, no mesmo terminal (os mesmos avisos valem):

```bash
git restore --source=HEAD --staged --worktree -- "$P" ":(exclude)$P/.claude"
git clean -fdx -e .claude -- "$P"
```

### Como validar

**1. Chamadas e códigos.** Os blocos de instalação acima mostram os status esperados nos dois modos.

**2. Endereço local.** Com um servidor em Execução Local no ar, a porta deve aparecer apenas em `127.0.0.1` (Linux):

```bash
ss -ltn | grep -E ':(5000|3000) '
```

**3. Comparar com o original.** O comparador da skill grava as respostas do original duas vezes e as confronta com as do código atual. O exemplo usa o projeto 2, cujo banco em memória recomeça a cada início. Rode na raiz, com o código refatorado e a porta 3000 livre.

> [!WARNING]
> O original escuta em todas as interfaces, sem autenticação, e usa dependências com vulnerabilidades. Rode-o apenas em uma rede de confiança.

```bash
RAIZ="$PWD"
COMPARA="$(mktemp -d)"
git worktree add --detach "$COMPARA/original" 6d1ce62
(cd "$COMPARA/original/ecommerce-api-legacy" && npm install)
(cd ecommerce-api-legacy && npm install)
cat > "$COMPARA/requisicoes.json" <<'EOF'
[
  {"name": "compra aprovada", "method": "POST", "path": "/api/checkout",
   "json": {"usr": "Ana", "eml": "ana@exemplo.com", "pwd": "uma-senha-de-teste", "c_id": 2, "card": "4111222233334444"}},
  {"name": "compra recusada", "method": "POST", "path": "/api/checkout",
   "json": {"usr": "Bia", "eml": "bia@exemplo.com", "pwd": "uma-senha-de-teste", "c_id": 1, "card": "5111222233334444"}},
  {"name": "relatorio", "method": "GET", "path": "/api/admin/financial-report"},
  {"name": "exclusao", "method": "DELETE", "path": "/api/users/1"}
]
EOF
grava() {
  (cd "$1" && exec node src/app.js > "$COMPARA/app.log" 2>&1) &
  sleep 2
  python3 "$RAIZ/ecommerce-api-legacy/.claude/skills/refactor-arch/scripts/http_contract.py" record "$COMPARA/requisicoes.json" http://127.0.0.1:3000 "$COMPARA/$2"
  kill %%; wait
}
grava "$COMPARA/original/ecommerce-api-legacy" original-1.json
grava "$COMPARA/original/ecommerce-api-legacy" original-2.json
grava "$RAIZ/ecommerce-api-legacy" refatorado.json
echo '{"exclusao": "Bug Funcional corrigido: a mensagem descrevia o defeito", "relatorio": "a ordem dos cursos variava e agora é fixa"}' > "$COMPARA/permitidas.json"
python3 ecommerce-api-legacy/.claude/skills/refactor-arch/scripts/http_contract.py compare "$COMPARA/original-1.json" "$COMPARA/original-2.json" "$COMPARA/refatorado.json" --allowed "$COMPARA/permitidas.json"
git worktree remove --force "$COMPARA/original"
rm -r "$COMPARA"
```

A mensagem da exclusão sempre muda. A ordem dos cursos no relatório pode mudar ou não, porque no original ela varia. As duas estão justificadas, e o comando `compare` termina com `0 not explained`. Este é um exemplo com quatro requisições, e não a conferência completa.

**4. Checklist.** Compare o resultado com os [checklists preenchidos](#checklist-de-validação) e com o [guia de validação da skill](code-smells-project/.claude/skills/refactor-arch/references/validation-guide.md).
