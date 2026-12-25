```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask
Files:   15 analyzed | ~1160 lines of code
Not read: none
```

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 10 | LOW: 3

## Findings

### [CRITICAL] Nenhuma rota exige autenticação e o token de login é falso
File: routes/user_routes.py:10, routes/user_routes.py:52, routes/user_routes.py:92, routes/user_routes.py:119-122, routes/user_routes.py:134, routes/user_routes.py:210, routes/task_routes.py:156, routes/task_routes.py:225, routes/report_routes.py:12, routes/report_routes.py:211

Description: Nenhuma rota verifica credencial. O login devolve `'fake-jwt-token-' + str(user.id)`, um valor previsível, sem assinatura e que nenhum código confere. `create_user` e `update_user` aceitam `role` do corpo, inclusive `admin`, e `User.is_admin` nunca é chamado. As linhas acima são as dez mais importantes. Ao todo são 19 rotas sensíveis sem controle, visíveis com `grep -n "_bp.route" routes/*.py` (20 resultados, dos quais só `/login` é público por natureza).

Impact: Quem alcança o servidor pode listar nomes e emails, trocar a senha de qualquer usuário com `PUT /users/1`, apagar contas com todas as suas tasks e ler os relatórios de produtividade.

Recommendation: Emitir no login um token assinado e com expiração, no mesmo campo `token`, e verificá-lo em middleware. Os níveis serão:
- **Público:** login, cadastro, `/` e `/health`.
- **Autenticado:** tasks, leitura de categorias e os próprios dados do usuário.
- **Administrador (`role` admin):** gestão de usuários, relatórios gerais e escrita de categorias.

No cadastro público, só um administrador poderá atribuir um `role` diferente de `user`. As novas exigências valem em produção, e o modo local continua aberto como hoje.

### [CRITICAL] Hash da senha devolvido nas respostas da API
File: models/user.py:16-25, routes/user_routes.py:33, routes/user_routes.py:85-86, routes/user_routes.py:129, routes/user_routes.py:209

Description: `User.to_dict` inclui o campo `password` com o hash armazenado. Ele é usado em `GET /users/<id>`, na criação, na atualização e no login.

Impact: Qualquer cliente obtém o hash de qualquer usuário percorrendo os ids em `GET /users/1`, `/users/2` e assim por diante. Como o hash é MD5 sem salt, senhas comuns são recuperadas com facilidade.

Recommendation: Serializar o usuário com uma lista explícita de campos públicos, sem `password`. É a única remoção de campo prevista no contrato.

### [CRITICAL] Senhas armazenadas com MD5 sem salt
File: models/user.py:27-32

Description: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()`, e `check_password` compara com o mesmo cálculo. MD5 é rápido e, sem salt, senhas iguais geram hashes iguais.

Impact: Uma cópia do banco ou uma única resposta vazada permite testar senhas em massa e entrar nas contas, inclusive em outros serviços onde a senha foi reutilizada.

Recommendation: Usar `generate_password_hash` e `check_password_hash` do Werkzeug, que já acompanha o Flask. Hashes MD5 existentes continuam aceitos no login e são regravados no formato novo nesse momento, para ninguém perder o acesso.

### [CRITICAL] Modo debug ligado e servidor exposto em todas as interfaces
File: app.py:34

Description: `app.run(debug=True, host='0.0.0.0', port=5000)` é fixo no código, e `python app.py` é o comando de execução do README. O debugger do Flask permite executar código Python pelo navegador. Ele é protegido por um PIN, no qual a documentação do Flask diz para não confiar como segurança.

Impact: Qualquer pessoa na rede alcança o debugger. Basta abrir `/tasks/search?priority=abc`, que gera uma exceção não tratada, para ver o stack trace com trechos do código. Quem obtiver o PIN executa código no servidor.

Recommendation: Debug desligado e host `127.0.0.1` por padrão, ajustáveis por variáveis de ambiente, com o debug recusado em produção.

### [HIGH] Regras de negócio, consultas e formatação dentro das rotas
File: routes/task_routes.py:11-63, routes/task_routes.py:85-154, routes/task_routes.py:156-223, routes/task_routes.py:273-299, routes/user_routes.py:42-90, routes/user_routes.py:92-132, routes/user_routes.py:134-151, routes/user_routes.py:185-211, routes/report_routes.py:12-101, routes/report_routes.py:103-223

Description: As funções de rota concentram o que deveria estar em camadas:
- `create_task`, `update_task`, `create_user` e `update_user` validam, consultam, gravam e formatam em sequência.
- `summary_report`, `user_report` e `task_stats` calculam indicadores.
- `delete_user` decide o que acontece com as tasks do usuário.
- `login` decide o acesso.

`Task.is_overdue` existe no model, mas as rotas refazem a regra. `report_routes.py` também abriga o CRUD de categorias, que é outro domínio.

Impact: As regras só podem ser exercitadas por requisição HTTP com banco, e acabam copiadas entre rotas. Quem procura categorias não as encontra pelo nome do arquivo.

Recommendation: Deixar regras e consultas nos models, o fluxo em controllers e só HTTP nas rotas, com arquivos próprios para categorias, relatórios e autenticação. As URLs não mudam.

### [HIGH] Segredos escritos no código
File: app.py:13, services/notification_service.py:9-10, seed.py:19, seed.py:26, seed.py:33

Description: `SECRET_KEY` está fixa (`supe***`), assim como o usuário e a senha (`***`) de uma conta em `smtp.gmail.com`. O seed também traz as senhas (`***`) dos usuários de demonstração, que são valores de exemplo e não pesam na severidade. A severidade é HIGH, e não CRITICAL, porque hoje nada no projeto assina dados com a chave nem instancia `NotificationService`.

Impact: Se a senha SMTP for real, quem lê o repositório pode enviar email em nome da aplicação. Com a chave conhecida, qualquer sessão ou token que venha a ser assinado com ela pode ser forjado.

Recommendation: Ler `SECRET_KEY` do ambiente em um módulo de configuração e impedir a inicialização em produção sem ela. A credencial SMTP sai junto com o serviço não usado. A troca da senha exposta precisa ser feita por você no provedor, caso ela seja real.

### [HIGH] CORS aberto para qualquer origem
File: app.py:15

Description: `CORS(app)` sem opções usa `origins='*'`, o padrão do flask-cors 4.0.0, em uma API com dados pessoais.

Impact: Uma página de qualquer site, aberta por alguém que tenha acesso à rede da API, consegue ler usuários e tasks pelo navegador dessa pessoa.

Recommendation: Definir as origens permitidas por variável de ambiente. Em produção, nenhuma origem externa é liberada sem configuração.

### [HIGH] flask-cors 4.0.0 com vulnerabilidades conhecidas
File: requirements.txt:3

Description: A versão fixada é afetada por dois avisos públicos. O CVE-2024-6221, de severidade alta e corrigido na 4.0.2, trata do cabeçalho `Access-Control-Allow-Private-Network` ligado por padrão. O CVE-2024-1681, corrigido na 4.0.1, permite injeção de linhas no log em nível debug.

Impact: Sites de origens permitidas podem alcançar a API em uma rede privada, e hoje todas as origens são permitidas. Com log em nível debug, um cliente pode forjar registros.

Recommendation: Atualizar para uma versão que corrija os dois avisos (4.0.2 ou superior) e conferir que os cabeçalhos CORS continuam corretos.

### [HIGH] Aplicação montada e conectada no momento da importação
File: app.py:9-31, seed.py:2

Description: `app` é criado no nível do módulo, com banco fixo, e `db.create_all()` roda na importação. Não há função que monte a aplicação recebendo a configuração. `seed.py` precisa importar `app` para acessar o banco.

Impact: Importar `app` já cria ou abre o `tasks.db`. Um teste não consegue apontar para outro banco sem editar o código ou alterar módulos antes da importação, e corre o risco de mexer nos dados de uso.

Recommendation: Criar uma função `create_app(config)` que monta configuração, banco, middlewares e rotas. O `app.py` fica só como ponto de entrada, e `python app.py` e `python seed.py` continuam funcionando.

### [MEDIUM] Consultas N+1 e contagens em série
File: routes/task_routes.py:42, routes/task_routes.py:51, routes/task_routes.py:275-281, routes/user_routes.py:22, routes/report_routes.py:19-30, routes/report_routes.py:55-56, routes/report_routes.py:163

Description: `get_tasks` busca usuário e categoria dentro do laço. `get_users` carrega todas as tasks de cada usuário só para contá-las. `summary_report` consulta as tasks de cada usuário, e `get_categories` faz uma contagem por categoria. Os totais por status e prioridade são contagens separadas, e as tasks são carregadas inteiras para contar atrasos.

Impact: `GET /users` e `GET /categories` fazem `1 + N` consultas. `GET /tasks` faz `1 + U + C`, uma por usuário e por categoria distintos. `GET /reports/summary` faz `16 + U`, ou seja, 516 consultas com 500 usuários.

Recommendation: Carregar os relacionamentos junto com as tasks e trocar as contagens por consultas agrupadas.

### [MEDIUM] Validação de entrada ausente ou incompleta
File: routes/task_routes.py:92-99, routes/task_routes.py:113-144, routes/task_routes.py:166-171, routes/task_routes.py:181-213, routes/task_routes.py:260-264, routes/user_routes.py:61-65, routes/user_routes.py:102-125, routes/user_routes.py:191-201, routes/report_routes.py:173-180, routes/report_routes.py:196-202

Description: Os campos são usados sem conferir o tipo, e a atualização valida menos que a criação:
- `priority: "3"`, `title: 123`, `tags: [1]`, email ou senha numéricos e `?priority=abc` geram exceção.
- `update_user` e `update_category` aceitam nome vazio, que a criação recusa. Com nome nulo, respondem 500.
- `update_category` falha se o corpo for `null`.
- `user_id: 0` e `category_id: 0` pulam a checagem de existência e são gravados.
- `is_valid_color` define o formato da cor, mas nenhuma rota a usa.

Impact: Erros do cliente aparecem como falha 500 do servidor. Também ficam gravados usuários e categorias sem nome e tasks que apontam para registros inexistentes. A severidade fica em MEDIUM porque esses registros continuam legíveis e corrigíveis pela própria API.

Recommendation: Validar tipo, presença e faixa na entrada, com as mesmas regras na criação e na atualização, e responder 400. A cor passa a seguir o formato `#RRGGBB` que o projeto já define.

### [MEDIUM] Functional Bug: "Concluídas nos últimos 7 dias" conta tasks apenas editadas
File: routes/report_routes.py:48-51, routes/report_routes.py:96, routes/task_routes.py:215, models/task.py:16

Description: `tasks_completed_last_7_days` conta tasks com status `done` e `updated_at` recente. Porém `updated_at` muda em qualquer edição, não só na conclusão. O nome do campo promete a data de conclusão, que o projeto não guarda.

Impact: Corrigir o título de uma task concluída há seis meses faz com que ela apareça como concluída nesta semana, inflando o indicador de quem acompanha a equipe.

Recommendation: Guardar `completed_at` quando a task passa para `done` e limpá-lo quando ela sai desse status. A coluna é opcional e será adicionada também a bancos existentes, sem apagar dados. Registros antigos sem esse valor continuam usando `updated_at`.

### [MEDIUM] Cálculos e serialização de task repetidos
File: routes/task_routes.py:17-39, routes/task_routes.py:71-80, routes/task_routes.py:283-287, routes/task_routes.py:296, routes/user_routes.py:162-180, routes/report_routes.py:33-37, routes/report_routes.py:67, routes/report_routes.py:132-135, routes/report_routes.py:151, models/task.py:50-60

Description: A regra de atraso está copiada em seis pontos das rotas, embora `Task.is_overdue` já a implemente. A taxa de conclusão é calculada em três lugares, com `calculate_percentage` importada e não usada. `get_tasks` e `get_user_tasks` montam o dicionário da task à mão, em vez de partir de `to_dict`.

Impact: Mudar a definição de atraso exige acertar seis cópias. Se uma ficar para trás, a listagem e o relatório passam a discordar sobre a mesma task.

Recommendation: Usar um único método de atraso, uma única função de percentual e um serializador compartilhado, mantendo os campos que cada rota devolve hoje.

### [MEDIUM] Regras de validação duplicadas e já divergentes
File: routes/task_routes.py:96-114, routes/task_routes.py:167-184, routes/user_routes.py:61-72, routes/user_routes.py:106-121, models/task.py:38-48, utils/helpers.py:19-23, utils/helpers.py:57-108, utils/helpers.py:110-116

Description: Limites de título, status, prioridade, email e papéis são reescritos na criação e na atualização, e de novo em `models/task.py` e `utils/helpers.py`. A lista de status aparece cinco vezes. As cópias já divergem: `process_task_data` remove espaços, converte prioridade em texto e aceita datas `dd/mm/aaaa`, o que as rotas não fazem.

Impact: Um status novo adicionado em um só lugar seria aceito na criação e recusado na atualização. Quem lê os helpers conclui que a API aceita formatos que ela recusa.

Recommendation: Um validador por recurso, usado na criação e na atualização, com as regras que as rotas aplicam hoje. As cópias restantes são removidas.

### [MEDIUM] Tratamento de erros repetido, silencioso e sem ponto central
File: routes/task_routes.py:62-63, routes/task_routes.py:151-154, routes/task_routes.py:221-223, routes/task_routes.py:236-238, routes/user_routes.py:87-90, routes/user_routes.py:130-132, routes/user_routes.py:149-151, routes/report_routes.py:186-188, routes/report_routes.py:207-209, routes/report_routes.py:221-223

Description: Há 12 blocos `except` nas rotas (`grep -n "except" routes/*.py`), e só os de `create_task` e `create_user` registram a causa. O registro é feito com `print`, em sete pontos das rotas, e não com log por nível. Não existe tratador central, então JSON malformado, rota inexistente e exceções não previstas respondem no formato padrão do Flask, não no `{'error': ...}` da API.

Impact: Uma falha de banco ao apagar uma task vira "Erro ao deletar" sem nenhum rastro para investigar. Dois cadastros simultâneos com o mesmo email terminam em 500, e não no 409 que a API já usa para esse caso.

Recommendation: Tratador central de erros com resposta JSON genérica, detalhes só no log por meio de `logging`, e conflito de email respondendo 409.

### [MEDIUM] API obsoleta: `datetime.utcnow()`
File: models/task.py:15-16, models/task.py:52, models/user.py:14, models/category.py:11, routes/task_routes.py:31, routes/task_routes.py:215, routes/user_routes.py:172, routes/report_routes.py:35, routes/report_routes.py:45, seed.py:66

Description: `datetime.utcnow()` é obsoleta desde o Python 3.12, a versão instalada no ambiente. São 23 ocorrências, que `grep -rno "utcnow" --include=*.py .` localiza.

Impact: Cada uso emite aviso de obsolescência, e a função pode ser removida em uma versão futura do Python, o que quebraria toda criação de registro.

Recommendation: Uma única função de data atual baseada em `datetime.now(timezone.utc)`, mantendo o valor sem fuso para preservar o formato gravado e devolvido hoje.

### [MEDIUM] API legada do SQLAlchemy: `Query.get()`
File: routes/task_routes.py:42, routes/task_routes.py:51, routes/task_routes.py:67, routes/task_routes.py:117, routes/task_routes.py:122, routes/task_routes.py:158, routes/user_routes.py:29, routes/user_routes.py:94, routes/report_routes.py:105, routes/report_routes.py:192

Description: `Model.query.get(id)` é legada no SQLAlchemy 2.0, a linha exigida pelo flask-sqlalchemy 3.1.1 (mínimo 2.0.16). São 16 ocorrências, localizadas com `grep -rn "query.get(" routes`.

Impact: O código fica preso a uma interface que o SQLAlchemy mantém só por compatibilidade, e cada chamada emite aviso de API legada.

Recommendation: Trocar por `db.session.get(Model, id)`, concentrado na camada de models.

### [MEDIUM] Seed apaga o banco e grava em quatro etapas sem transação única
File: seed.py:11-14, seed.py:37, seed.py:63, seed.py:92

Description: O script apaga todas as tasks, usuários e categorias e confirma a exclusão antes de inserir qualquer coisa. Depois faz mais três `commit` separados. Nada impede que ele rode em produção. A severidade é MEDIUM, e não HIGH, porque é um script manual, fora do caminho das requisições.

Impact: Uma falha no meio deixa o banco sem os dados antigos e com os novos pela metade. Se for executado no ambiente errado, apaga tudo e cria um administrador com senha conhecida.

Recommendation: Uma única transação com rollback em caso de erro, e recusa de execução em produção.

### [MEDIUM] Configuração de ambiente fixa no código
File: app.py:11, app.py:34, services/notification_service.py:7-8

Description: O endereço do banco, a porta da API e o servidor SMTP são literais. `python-dotenv` está nas dependências, mas nada lê variáveis de ambiente.

Impact: Usar outro banco ou outra porta em produção exige editar o código, e desenvolvimento e produção tendem a compartilhar os mesmos valores por engano.

Recommendation: Módulo de configuração que lê o ambiente, com os valores atuais de banco e porta como padrão local, e um `.env.example` documentando as variáveis.

### [LOW] Números e textos mágicos nas regras
File: routes/task_routes.py:96-99, routes/task_routes.py:104, routes/task_routes.py:113, routes/task_routes.py:167-169, routes/task_routes.py:182, routes/user_routes.py:64, routes/user_routes.py:115, routes/report_routes.py:45, routes/report_routes.py:129, routes/report_routes.py:180

Description: Limites de título, faixa de prioridade, tamanho mínimo de senha, janela de 7 dias, corte de alta prioridade e cor padrão são literais nas condições. Parte deles já tem constante em `utils/helpers.py:110-116`, que nenhum código usa.

Impact: Quem altera `MIN_PASSWORD_LENGTH` acredita ter mudado a regra, mas nada acontece.

Recommendation: Constantes nomeadas junto ao model a que pertencem, usadas por todas as regras.

### [LOW] Código morto e dependências sem uso
File: app.py:7, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, models/task.py:3, models/task.py:38-60, models/user.py:34-38, utils/helpers.py:1-116, services/notification_service.py:1-48, requirements.txt:4-6

Description: O que não é usado:
- **Imports:** `os`, `sys` e `json` em `app.py`; toda a linha 7 de `task_routes.py`; `hashlib` e `json` em `user_routes.py`; os helpers e `json` em `report_routes.py`; `json` em `models/task.py`.
- **Métodos:** `validate_status`, `validate_priority`, `is_overdue` e `is_admin`.
- **Módulos:** nenhuma função de `utils/helpers.py` é chamada pela aplicação, e `NotificationService` nunca é instanciado. Além disso, `notify_task_assigned` registra a notificação mesmo quando `send_email` devolve `False`.
- **Dependências:** `marshmallow` e `requests` nunca são importados, assim como `python-dotenv`.

Impact: O projeto aparenta notificar usuários e validar dados por caminhos que nunca executam, e instala pacotes sem necessidade.

Recommendation: Passar a usar `is_overdue`, `is_admin`, o cálculo de percentual e o formato de cor. Usar `python-dotenv` na configuração. Remover o restante, inclusive `NotificationService`, porque ligá-lo criaria um envio de emails que a API não faz hoje. Se as notificações forem desejadas, sugiro tratá-las depois como funcionalidade própria.

### [LOW] Nomes que não comunicam
File: routes/task_routes.py:242-247, routes/report_routes.py:24-28, routes/report_routes.py:192, models/task.py:45, models/user.py:27-31, models/category.py:14, seed.py:16-61, seed.py:78-79

Description: Em `search_tasks`, `query` guarda o texto buscado, enquanto a consulta de fato se chama `tasks`. Há também `p1` a `p5` para contagens por prioridade, `cat` para categoria, `p`, `pwd` e `d` nos models, e `u1`, `c1` e `td` no seed.

Impact: O leitor precisa voltar ao início da função para saber o que cada nome representa. No relatório, trocar `p1` por `p2` passaria despercebido.

Recommendation: Nomes que digam o que o valor representa, como `search_term`, `tasks_by_priority`, `category` e `password`.

```
================================
Total: 22 findings
================================
```
