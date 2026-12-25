# code-smells-project: aplicação respondendo

Coletado sobre uma cópia do código refatorado, com ambiente virtual fora do repositório. Token mascarado e respostas longas cortadas.

```
== Execução local: python app.py, sem .env ==
$ ss -ltn (porta 5000): ['127.0.0.1:5000']
$ GET /
  200 {"endpoints": {"health": "/health", "login": "/login", "pedidos": "/pedidos", "produtos": "/produtos", "relatorios": "/relatorios/vendas", "usuarios": "/usuarios"}, "mensagem": "Bem-vindo à API da Loja", "versao": "1.0.0…
$ GET /health
  200 {"ambiente": "local", "counts": {"pedidos": 0, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
$ GET /produtos/1
  200 {"dados": {"ativo": 1, "categoria": "informatica", "criado_em": "2026-12-25 14:27:56", "descricao": "Notebook potente para jogos", "estoque": 10, "id": 1, "nome": "Notebook Gamer", "preco": 5999.99}, "sucesso": true}
$ GET /produtos/busca?q=Gamer
  200 {"dados": [{"ativo": 1, "categoria": "informatica", "criado_em": "2026-12-25 14:27:56", "descricao": "Notebook potente para jogos", "estoque": 10, "id": 1, "nome": "Notebook Gamer", "preco": 5999.99}, {"ativo": 1, "categ…
$ POST /login
  200 {"dados": {"email": "joao@email.com", "id": 2, "nome": "João Silva", "tipo": "cliente"}, "mensagem": "Login OK", "sucesso": true, "token": "<mascarado>"}
$ GET /usuarios/2
  200 {"dados": {"criado_em": "2026-12-25 14:27:56", "email": "joao@email.com", "id": 2, "nome": "João Silva", "tipo": "cliente"}, "sucesso": true}
$ POST /pedidos
  201 {"dados": {"pedido_id": 1, "total": 5999.99}, "mensagem": "Pedido criado com sucesso", "sucesso": true}
$ GET /pedidos/usuario/2
  200 {"dados": [{"criado_em": "2026-12-25 14:27:57", "id": 1, "itens": [{"preco_unitario": 5999.99, "produto_id": 1, "produto_nome": "Notebook Gamer", "quantidade": 1}], "status": "pendente", "total": 5999.99, "usuario_id": 2…
$ PUT /pedidos/1/status
  200 {"mensagem": "Status atualizado", "sucesso": true}
$ GET /relatorios/vendas
  200 {"dados": {"desconto_aplicavel": 300.0, "faturamento_bruto": 5999.99, "faturamento_liquido": 5699.99, "pedidos_aprovados": 1, "pedidos_cancelados": 0, "pedidos_pendentes": 0, "ticket_medio": 5999.99, "total_pedidos": 1},…
$ PUT /pedidos/999/status
  404 {"erro": "Pedido não encontrado"}
$ POST /pedidos
  400 {"erro": "Quantidade deve ser maior que zero"}
$ POST /admin/query
  400 {"erro": "Apenas consultas de leitura são permitidas"}

-- log da aplicação --
2026-12-25 11:27:56,532 INFO src.app: Iniciando em modo local
2026-12-25 11:27:56,532 WARNING src.app: SECRET_KEY não definida: usando uma chave temporária, os tokens expiram ao reiniciar
2026-12-25 11:27:56,532 WARNING src.app: Modo local: as rotas sensíveis respondem sem credencial. Use APP_ENV=production para protegê-las
 * Serving Flask app 'src.app'
 * Debug mode: off
2026-12-25 11:27:56,893 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-25 11:27:56,894 INFO werkzeug: Press CTRL+C to quit
2026-12-25 11:27:56,975 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:56] "GET /health HTTP/1.1" 200 -
2026-12-25 11:27:56,982 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:56] "GET / HTTP/1.1" 200 -
2026-12-25 11:27:56,985 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:56] "GET /health HTTP/1.1" 200 -
2026-12-25 11:27:56,988 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:56] "GET /produtos/1 HTTP/1.1" 200 -
2026-12-25 11:27:56,990 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:56] "GET /produtos/busca?q=Gamer HTTP/1.1" 200 -
2026-12-25 11:27:57,105 INFO src.controllers.usuario_controller: Login do usuário 2
2026-12-25 11:27:57,106 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "POST /login HTTP/1.1" 200 -
2026-12-25 11:27:57,109 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /usuarios/2 HTTP/1.1" 200 -
2026-12-25 11:27:57,115 INFO src.controllers.pedido_controller: Pedido 1 criado
2026-12-25 11:27:57,115 INFO src.services.notificacoes: [simulado] Email: pedido 1 criado para o usuário 2
2026-12-25 11:27:57,115 INFO src.services.notificacoes: [simulado] SMS: seu pedido 1 foi recebido
2026-12-25 11:27:57,115 INFO src.services.notificacoes: [simulado] Push: novo pedido 1 recebido pelo sistema
2026-12-25 11:27:57,116 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "POST /pedidos HTTP/1.1" 201 -
2026-12-25 11:27:57,118 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /pedidos/usuario/2 HTTP/1.1" 200 -
2026-12-25 11:27:57,125 INFO src.controllers.pedido_controller: Pedido 1 mudou para aprovado
2026-12-25 11:27:57,125 INFO src.services.notificacoes: [simulado] Pedido 1 foi aprovado. Preparar envio.
2026-12-25 11:27:57,125 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "PUT /pedidos/1/status HTTP/1.1" 200 -
2026-12-25 11:27:57,129 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /relatorios/vendas HTTP/1.1" 200 -
2026-12-25 11:27:57,131 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "PUT /pedidos/999/status HTTP/1.1" 404 -
2026-12-25 11:27:57,134 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "POST /pedidos HTTP/1.1" 400 -
2026-12-25 11:27:57,137 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "POST /admin/query HTTP/1.1" 400 -

== Produção: APP_ENV=production, segredos de teste gerados para esta execução ==
$ GET /health  (sem credencial)
  200 {"ambiente": "producao", "counts": {"pedidos": 1, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
$ GET /usuarios  (sem credencial)
  401 {"erro": "Autenticação necessária"}
$ POST /admin/reset-db  (sem credencial)
  403 {"erro": "Acesso negado"}
$ GET /usuarios  (ADMIN_TOKEN)
  200 {"dados": [{"criado_em": "2026-12-25 14:27:56", "email": "admin@loja.com", "id": 1, "nome": "Admin", "tipo": "admin"}, {"criado_em": "2026-12-25 14:27:56", "email": "joao@email.com", "id": 2, "nome": "João Silva", "tipo"…

-- log da aplicação --
2026-12-25 11:27:57,820 INFO src.app: Iniciando em modo producao
 * Serving Flask app 'src.app'
 * Debug mode: off
2026-12-25 11:27:57,831 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-25 11:27:57,831 INFO werkzeug: Press CTRL+C to quit
2026-12-25 11:27:57,846 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /health HTTP/1.1" 200 -
2026-12-25 11:27:57,848 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /health HTTP/1.1" 200 -
2026-12-25 11:27:57,849 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /usuarios HTTP/1.1" 401 -
2026-12-25 11:27:57,850 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "POST /admin/reset-db HTTP/1.1" 403 -
2026-12-25 11:27:57,852 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:57] "GET /usuarios HTTP/1.1" 200 -

== Produção sem ADMIN_TOKEN (falha aceita pelo responsável) ==
$ POST /admin/query
  403 {"erro": "Acesso negado"}
$ POST /admin/reset-db
  403 {"erro": "Acesso negado"}

-- log da aplicação --
2026-12-25 11:27:58,534 INFO src.app: Iniciando em modo producao
2026-12-25 11:27:58,535 WARNING src.app: ADMIN_TOKEN não definido: /admin/query e /admin/reset-db sempre responderão 403
 * Serving Flask app 'src.app'
 * Debug mode: off
2026-12-25 11:27:58,546 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-12-25 11:27:58,546 INFO werkzeug: Press CTRL+C to quit
2026-12-25 11:27:58,560 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:58] "GET /health HTTP/1.1" 200 -
2026-12-25 11:27:58,562 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:58] "POST /admin/query HTTP/1.1" 403 -
2026-12-25 11:27:58,563 INFO werkzeug: 127.0.0.1 - - [25/Dec/2026 11:27:58] "POST /admin/reset-db HTTP/1.1" 403 -
```
