# Refatoração Arquitetural Automatizada com Skills

Entrega do desafio de criação de Skills do MBA em Engenharia de Software com IA da FullCycle: uma skill do Claude Code, `refactor-arch`, que analisa, audita e refatora projetos legados para o padrão MVC.

- [Enunciado do desafio](docs/DESAFIO.md), copiado sem alterações
- [Glossário](GLOSSARY.md) e [decisões de arquitetura](docs/adr/)

O enunciado e o código original dos três projetos vêm do commit [`6d1ce62`](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/commit/6d1ce62) do repositório base.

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
