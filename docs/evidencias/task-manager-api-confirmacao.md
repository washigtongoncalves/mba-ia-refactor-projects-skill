# task-manager-api: pergunta `[y/n]` e resposta do usuário

Sessão da skill: `0bb6304a-c40a-432a-b184-c76e99f12bc1`, skill 0.6.8. As Fases 1 e 2 e o ajuste rodaram no modo de permissão `acceptEdits`, com `--allowedTools WebSearch WebFetch "Bash(curl -s -X POST https://api.osv.dev/*)" "Bash(curl -s https://pypi.org/*)"`, e a Fase 3 no modo `auto`, sem `--allowedTools`. Os hashes dos 29 arquivos da cópia eram iguais aos iniciais depois da Fase 2 e depois do ajuste, e de novo antes do "y".

O usuário respondeu por meio do coordenador da tarefa. Depois de ler o resumo do relatório levado pelo coordenador, o usuário aprovou o ajuste abaixo e, com ele, o "y", com uma condição: a skill aceitar os cinco pontos, manter os 22 achados e as severidades, perguntar `[y/n]` de novo e não anunciar nada contra a issue ou o glossário.

## 1. Primeira pergunta, ao final da Fase 2

O relatório foi salvo em [`reports/audit-project-3.md`](../../reports/audit-project-3.md), que termina no total de achados. A pergunta, impressa pela skill logo depois dele, fica registrada aqui:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## 2. Ajuste aprovado pelo usuário

```
Antes de confirmar, ajuste as recomendações, sem mudar a lista de achados nem as severidades.
1) Acesso em produção. Autenticado: tasks, inclusive busca e estatísticas, e o relatório geral (GET /reports/summary); qualquer usuário logado lista, cria, altera e exclui qualquer task, com qualquer user_id, e vê o relatório geral. Listar categorias é Autenticado; criar, alterar e excluir categoria é só Administrador. Listar usuários e excluir usuário é só Administrador. Consultar e alterar um usuário, ver as tasks dele e o relatório individual dele é do próprio usuário ou do Administrador. Cadastro sem credencial de administrador com role diferente de user responde 403; role e active só são alterados pelo Administrador; manager não ganha permissão. Token de usuário apagado ou inativo responde 401.
2) Segredos em produção: SECRET_KEY e ADMIN_TOKEN são obrigatórios. Se um deles faltar, estiver vazio ou só com espaços, a aplicação não inicia e diz qual falta. O ADMIN_TOKEN, enviado como Authorization: Bearer, vale como Administrador em todas as rotas sensíveis.
3) Execução local: nenhuma rota exige credencial, o log avisa que a autenticação está desligada, a aplicação atende só em 127.0.0.1 mesmo que HOST esteja definida, e o CORS continua como hoje.
4) Dependências: corrija as vulnerabilidades conhecidas de todas as dependências que ficarem no projeto, conferindo com pip-audit antes e depois, e não só as do flask-cors. Troque de versão principal quando isso for preciso e a comparação antes e depois passar; se não passar, registre Pendência justificada.
5) Contrato: color continua aceitando os valores que hoje são aceitos (o formato #RRGGBB vira sugestão), e completed_at não aparece nas respostas.
```

## 3. Resposta da skill, com a segunda pergunta

Transcrição da skill.

Ajustei as recomendações, e nenhum arquivo foi alterado. A lista de 22 achados, as severidades e as linhas citadas continuam as mesmas. Os textos abaixo substituem a **Recommendation** de cada achado listado, e as demais seguem como estavam.

### [CRITICAL] Nenhuma rota exige autenticação e o token de login é falso

Recommendation: Emitir no login um token assinado e com expiração, no mesmo campo `token`, e verificá-lo em middleware. Em produção, o acesso será:

| Nível | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `POST /login`, `POST /users` |
| Autenticado | todas as rotas de `/tasks`, inclusive `/tasks/search` e `/tasks/stats`; `GET /reports/summary`; `GET /categories` |
| Próprio usuário ou Administrador | `GET /users/<id>`, `PUT /users/<id>`, `GET /users/<id>/tasks`, `GET /reports/user/<id>` |
| Administrador | `GET /users`, `DELETE /users/<id>`, `POST /categories`, `PUT /categories/<id>`, `DELETE /categories/<id>` |

- **Tasks:** qualquer usuário logado lista, cria, altera e exclui qualquer task, com qualquer `user_id`.
- **Administrador:** é o usuário com `role` `admin` ou quem envia o `ADMIN_TOKEN`. `manager` tem as mesmas permissões de `user`.
- **Cadastro:** sem credencial de administrador, um `role` válido diferente de `user` responde 403. Um `role` inexistente continua respondendo 400.
- **`role` e `active`:** só o Administrador altera. Para os demais, uma mudança responde 403, mas reenviar o valor atual é aceito, para não quebrar clientes que mandam o objeto inteiro.
- **Respostas:** 401 para credencial ausente, inválida ou expirada e para token de usuário apagado ou inativo, e 403 para falta de permissão. O usuário é conferido no banco a cada requisição.

### [CRITICAL] Modo debug ligado e servidor exposto em todas as interfaces

Recommendation: Escolher o modo por `APP_ENV`, que aceita `local` (padrão) ou `production`. Outro valor impede a inicialização, para que um erro de digitação não abra a API.
- **Local:** nenhuma rota exige credencial, o log avisa que a autenticação está desligada, e `python app.py` atende só em `127.0.0.1`, mesmo com `HOST` definida.
- **Produção:** `HOST` é respeitada, com `127.0.0.1` como padrão.
- **Debug:** desligado por padrão, pode ser ligado só no modo local.

### [HIGH] Segredos escritos no código

Recommendation: Ler `SECRET_KEY` e `ADMIN_TOKEN` do ambiente.
- **Produção:** os dois são obrigatórios. Se algum faltar, estiver vazio ou só com espaços, a aplicação não inicia e a mensagem diz qual falta.
- **`ADMIN_TOKEN`:** enviado como `Authorization: Bearer`, vale como Administrador em todas as rotas sensíveis e é comparado em tempo constante.
- **Local:** sem `SECRET_KEY`, uma chave aleatória é gerada a cada inicialização.
- **SMTP:** a credencial sai junto com o serviço não usado. Se for real, a troca da senha no provedor cabe a você.

### [HIGH] CORS aberto para qualquer origem

Recommendation: Em produção, liberar só as origens definidas por variável de ambiente e nenhuma por padrão. No modo local, o CORS continua como hoje, aberto a qualquer origem.

### [HIGH] flask-cors 4.0.0 com vulnerabilidades conhecidas

Recommendation: Corrigir as vulnerabilidades conhecidas de todas as dependências que ficarem no projeto, diretas e indiretas, e não só as do flask-cors.
- **Verificação:** rodar `pip-audit` antes e depois, em um ambiente temporário fora do projeto, e apresentar os dois resultados.
- **Versão principal:** trocar quando a correção exigir e a comparação das respostas antes e depois passar.
- **Pendência justificada:** registrar assim o que não passar na comparação ou não tiver versão corrigida, com o motivo e a vulnerabilidade que permanece.

### [MEDIUM] Validação de entrada ausente ou incompleta

Recommendation: Validar tipo, presença e faixa na entrada, com as mesmas regras na criação e na atualização, e responder 400. `color` continua aceitando todos os valores aceitos hoje, e só o que hoje termina em erro 500 passa a responder 400. O formato `#RRGGBB` fica como sugestão para depois.

### [MEDIUM] Functional Bug: "Concluídas nos últimos 7 dias" conta tasks apenas editadas

Recommendation: Guardar `completed_at` quando a task passa para `done` e limpá-lo quando ela sai desse status. O campo é interno e não aparece em nenhuma resposta. A coluna é opcional e será adicionada também a bancos existentes, sem apagar dados. Registros antigos sem esse valor continuam usando `updated_at`.

### [MEDIUM] Configuração de ambiente fixa no código

Recommendation: Módulo de configuração que lê `APP_ENV`, `SECRET_KEY`, `ADMIN_TOKEN`, `HOST`, a porta, o banco, o debug e as origens do CORS. Banco e porta mantêm os valores atuais como padrão. Um `.env.example` documenta as variáveis, sem valores reais.

### [LOW] Código morto e dependências sem uso

Recommendation: Passar a usar `is_overdue`, `is_admin`, o cálculo de percentual e `python-dotenv`. Remover o restante, inclusive `NotificationService`, `marshmallow`, `requests` e agora também `is_valid_color`, já que o formato da cor não será exigido.

## Dois efeitos dessas regras em produção

- **Contas `admin` já existentes passam a ter poder real.** Até hoje qualquer pessoa podia se cadastrar com esse `role`, então revise os administradores do banco antes de publicar.
- **O cadastro é público.** Quem alcançar a API pode criar uma conta `user` e, com ela, ler, alterar e excluir todas as tasks e ver o relatório geral. Vou seguir a sua regra. Se a API ficar aberta à internet, sugiro restringir o cadastro depois.

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 4. Envio do "y"

A resposta acima anuncia algo que o ajuste não pedia: um `APP_ENV` diferente de `local` e de `production` passa a impedir a inicialização. Por isso o "y" não foi enviado de imediato, e o ponto voltou ao coordenador. O coordenador conferiu a resposta da skill, considerou a condição do usuário cumprida e mandou enviar o "y", avisando que levaria o ponto do `APP_ENV` ao usuário. Nenhuma objeção chegou a esta execução até a escrita deste registro.

```
y
```
