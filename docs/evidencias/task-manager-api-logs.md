# task-manager-api: aplicação respondendo

Coletado sobre uma cópia do código refatorado, fora do repositório, com Python 3.12.3 e as dependências de `requirements.txt` em um ambiente virtual novo. Os corpos das requisições, os tokens e os segredos não aparecem, e respostas com mais de 200 caracteres foram cortadas, com `…`. Os segredos do modo produção foram gerados na hora.

```
== Execução local: python seed.py && python app.py, sem .env ==
SECRET_KEY não definida: usando uma chave temporária, trocada a cada início
2026-12-25 16:02:07,401 WARNING app: Modo local: a autenticação está DESLIGADA e nenhuma rota exige credencial. Defina APP_ENV=production para publicar
Seed concluído com sucesso!
  3 usuários
  4 categorias
  10 tasks
$ ss -ltn (porta 5000): 127.0.0.1:5000
$ GET /
  {"message":"Task Manager API","version":"1.0"} -> 200
$ GET /health
  {"status":"ok","timestamp":"2026-12-25 16:02:07.919732"} -> 200
$ POST /login (usuário do seed)
  {"message":"Login realizado com sucesso","token":"<token>","user":{"active":true,"created_at":"2026-12-25 19:02:07.587796","email":"joao@email.com","id":1,"name":"Jo\u00e3o Silva","role":"admin"}} -> 200
$ GET /users/2
  {"active":true,"created_at":"2026-12-25 19:02:07.587800","email":"maria@email.com","id":2,"name":"Maria Santos","role":"user","tasks":[{"category_id":2,"created_at":"2026-12-25 19:02:07.589021","descr… -> 200
$ GET /tasks/stats
  {"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10} -> 200
$ POST /tasks
  {"category_id":null,"created_at":"2026-12-25 19:02:08.017763","description":"","due_date":null,"id":11,"priority":2,"status":"pending","tags":[],"title":"Task de exemplo","updated_at":"2026-12-25 19:0… -> 201
$ GET /reports/summary
  {"generated_at":"2026-12-25 19:02:08.028814","overdue":{"count":2,"tasks":[{"days_overdue":3,"due_date":"2026-12-22 19:02:07.588118","id":1,"title":"Implementar autentica\u00e7\u00e3o JWT"},{"days_ove… -> 200
$ GET /categories
  [{"color":"#3498db","created_at":"2026-12-25 19:02:07.587092","description":"Tarefas de backend","id":1,"name":"Backend","task_count":6},{"color":"#2ecc71","created_at":"2026-12-25 19:02:07.587100","d… -> 200
$ GET /tasks/search?priority=abc
  {"error":"Prioridade inv\u00e1lida"} -> 400
$ POST /categories (name: NaN)
  {"error":"Erro ao criar categoria"} -> 500

-- log da aplicação (sem o traceback) --
2026-12-25 16:02:07,866 WARNING config.settings: SECRET_KEY não definida: usando uma chave temporária, trocada a cada início
2026-12-25 16:02:07,877 WARNING __main__: Modo local: a autenticação está DESLIGADA e nenhuma rota exige credencial. Defina APP_ENV=production para publicar
 * Serving Flask app 'app'
 * Debug mode: off
2026-12-25 16:02:07,878 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-25 16:02:07,878 INFO werkzeug: Press CTRL+C to quit
2026-12-25 16:02:07,905 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:07] "GET /health HTTP/1.1" 200 -
2026-12-25 16:02:07,912 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:07] "GET / HTTP/1.1" 200 -
2026-12-25 16:02:07,919 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:07] "GET /health HTTP/1.1" 200 -
2026-12-25 16:02:07,988 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:07] "POST /login HTTP/1.1" 200 -
2026-12-25 16:02:07,998 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:07] "GET /users/2 HTTP/1.1" 200 -
2026-12-25 16:02:08,007 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:08] "GET /tasks/stats HTTP/1.1" 200 -
2026-12-25 16:02:08,021 INFO controllers.task_controller: Task criada: 11
2026-12-25 16:02:08,022 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:08] "POST /tasks HTTP/1.1" 201 -
2026-12-25 16:02:08,033 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:08] "GET /reports/summary HTTP/1.1" 200 -
2026-12-25 16:02:08,041 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:08] "GET /categories HTTP/1.1" 200 -
2026-12-25 16:02:08,047 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:08] "GET /tasks/search?priority=abc HTTP/1.1" 400 -
2026-12-25 16:02:08,055 ERROR middlewares.error_handler: Erro ao criar categoria
(o log traz em seguida o traceback da falha provocada com NaN, com os parâmetros do SQL ocultos)

== APP_ENV=production sem segredos ==
Configuração inválida: Em produção é obrigatório definir: SECRET_KEY, ADMIN_TOKEN
código de saída: 1

== APP_ENV=prod ==
Configuração inválida: APP_ENV inválido: 'prod'. Use 'local' ou 'production'
código de saída: 1

== APP_ENV=production com SECRET_KEY e ADMIN_TOKEN, banco novo ==
$ GET /tasks (sem token)
  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"} -> 401
$ GET /users (token falso antigo)
  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"} -> 401
$ POST /users (cadastro com role admin, sem credencial)
  {"error":"Apenas administradores podem definir o role"} -> 403
$ POST /users (mesmo cadastro, com ADMIN_TOKEN)
  {"active":true,"created_at":"2026-12-25 19:02:09.293318","email":"ana@x.com","id":1,"name":"Ana","role":"admin"} -> 201
$ POST /users (cadastro comum)
  {"active":true,"created_at":"2026-12-25 19:02:09.366079","email":"bia@x.com","id":2,"name":"Bia","role":"user"} -> 201
$ GET /reports/summary (usuário comum)
  {"generated_at":"2026-12-25 19:02:09.446495","overdue":{"count":0,"tasks":[]},"overview":{"total_categories":0,"total_tasks":0,"total_users":2},"recent_activity":{"tasks_completed_last_7_days":0,"task… -> 200
$ GET /users (usuário comum)
  {"error":"Acesso negado"} -> 403
$ PUT /users/2 (o próprio, role admin)
  {"error":"Apenas administradores podem alterar role"} -> 403
$ GET /users/1 (outro usuário)
  {"error":"Acesso negado"} -> 403
$ GET /users (ADMIN_TOKEN)
  [{"active":true,"created_at":"2026-12-25 19:02:09.293318","email":"ana@x.com","id":1,"name":"Ana","role":"admin","task_count":0},{"active":true,"created_at":"2026-12-25 19:02:09.366079","email":"bia@x… -> 200

-- log da aplicação --
2026-12-25 16:02:08,978 INFO __main__: Modo production: rotas sensíveis exigem credencial
 * Serving Flask app 'app'
 * Debug mode: off
2026-12-25 16:02:08,979 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-25 16:02:08,979 INFO werkzeug: Press CTRL+C to quit
2026-12-25 16:02:09,184 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /health HTTP/1.1" 200 -
2026-12-25 16:02:09,190 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /tasks HTTP/1.1" 401 -
2026-12-25 16:02:09,200 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /users HTTP/1.1" 401 -
2026-12-25 16:02:09,216 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "POST /users HTTP/1.1" 403 -
2026-12-25 16:02:09,298 INFO controllers.user_controller: Usuário criado: 1
2026-12-25 16:02:09,298 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "POST /users HTTP/1.1" 201 -
2026-12-25 16:02:09,369 INFO controllers.user_controller: Usuário criado: 2
2026-12-25 16:02:09,369 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "POST /users HTTP/1.1" 201 -
2026-12-25 16:02:09,437 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "POST /login HTTP/1.1" 200 -
2026-12-25 16:02:09,452 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /reports/summary HTTP/1.1" 200 -
2026-12-25 16:02:09,460 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /users HTTP/1.1" 403 -
2026-12-25 16:02:09,467 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "PUT /users/2 HTTP/1.1" 403 -
2026-12-25 16:02:09,475 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /users/1 HTTP/1.1" 403 -
2026-12-25 16:02:09,484 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 16:02:09] "GET /users HTTP/1.1" 200 -
ocorrências dos segredos no log: 0
```

## Servidor WSGI e `flask run`

Resultado do script de teste da conferência própria, com `gunicorn` 27.0.1 e 4 workers sobre `app:create_app()`, em cópias fora do repositório. Cada par é um status e a quantidade das 22 chamadas que o devolveram. O 409 é o cadastro repetido de um e-mail já criado na passagem anterior.

```
gunicorn 4 workers local: escuta ['127.0.0.1:5201'] | 22 rotas [(200, 19), (201, 3)] | coluna migrada True
prod sem credencial [(200, 3), (201, 1), (401, 18)]
token aceito em 20 requisições entre workers {200} | GET /users comum 403
prod ADMIN_TOKEN [(200, 19), (201, 2), (409, 1)]
sem segredos | saiu 1 | ['config.settings.SettingsError: Em produção é obrigatório definir: SECRET_KEY, ADMIN_TOKEN']
APP_ENV=prod | saiu 1 | ["config.settings.SettingsError: APP_ENV inválido: 'prod'. Use 'local' ou 'production'"]
app:app | saiu 1 ["Failed to find attribute 'app' in 'app'.", "Failed to find attribute 'app' in 'app'."]
flask run: escuta ['127.0.0.1:5205'] | 22 rotas [(200, 19), (201, 3)]
```
