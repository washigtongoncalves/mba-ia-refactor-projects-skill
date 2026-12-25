# ecommerce-api-legacy: aplicação respondendo

Coletado sobre uma cópia do código refatorado, fora do repositório, com Node 24.15.0, depois de `npm install`. O token e os corpos das requisições não aparecem.

```
== Execução local: npm start, sem .env ==
$ ss -ltn (porta 3000): 127.0.0.1:3000
$ POST /api/checkout (aprovado)
  {"msg":"Sucesso","enrollment_id":2} -> 200
$ POST /api/checkout (recusado)
  Pagamento recusado -> 400
$ GET /api/admin/financial-report
  [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":497,"students":[{"student":"Ana","paid":497}]}] -> 200
$ DELETE /api/users/1
  Usuário deletado com suas matrículas e pagamentos. -> 200
$ GET /api/admin/financial-report
  [{"course":"Clean Architecture","revenue":0,"students":[]},{"course":"Docker","revenue":497,"students":[{"student":"Ana","paid":497}]}] -> 200
$ DELETE /api/users/999
  Usuário deletado com suas matrículas e pagamentos. -> 200
$ POST /api/checkout (cartão numérico)
  Bad Request -> 400

-- log da aplicação --

> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js

2026-12-25T17:50:29.893Z [WARN] Modo local: as rotas administrativas respondem sem credencial
2026-12-25T17:50:29.935Z [INFO] LMS rodando em http://127.0.0.1:3000 (modo local)
2026-12-25T17:50:31.291Z [INFO] Checkout concluído { courseId: 2, enrollmentId: 2 }
2026-12-25T17:50:31.300Z [INFO] Pagamento recusado { courseId: 1 }

== APP_ENV=production sem ADMIN_TOKEN ==

> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js

2026-12-25T17:50:32.006Z [ERROR] A aplicação não iniciou: ADMIN_TOKEN é obrigatório quando APP_ENV=production
código de saída: 1

== APP_ENV=production com ADMIN_TOKEN, banco novo em memória ==
$ GET /api/admin/financial-report (sem token)
  Acesso negado -> 403
$ DELETE /api/users/1 (token errado)
  Acesso negado -> 403
$ GET /api/admin/financial-report (token correto, antes de qualquer compra)
  [{"course":"Clean Architecture","revenue":0,"students":[]},{"course":"Docker","revenue":0,"students":[]}] -> 200
$ POST /api/checkout (sem token)
  {"msg":"Sucesso","enrollment_id":1} -> 200
$ GET /api/admin/financial-report (token correto)
  [{"course":"Clean Architecture","revenue":0,"students":[]},{"course":"Docker","revenue":497,"students":[{"student":"Ana","paid":497}]}] -> 200
$ DELETE /api/users/1 (token correto)
  Usuário deletado com suas matrículas e pagamentos. -> 200

-- log da aplicação --

> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js

2026-12-25T17:50:32.174Z [WARN] Banco em memória: os dados somem ao reiniciar. Defina DATABASE_PATH para guardá-los
2026-12-25T17:50:32.184Z [INFO] LMS rodando em http://127.0.0.1:3000 (modo production)
2026-12-25T17:50:33.581Z [INFO] Checkout concluído { courseId: 2, enrollmentId: 1 }
```
