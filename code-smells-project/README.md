# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Modos

| | Local (padrão) | Produção (`APP_ENV=production`) |
|---|---|---|
| Rotas sensíveis | Respondem sem credencial | Exigem credencial |
| Endereço | Só `127.0.0.1` | `HOST` |
| `SECRET_KEY` | Temporária, se não for definida | Obrigatória |
| Dados de exemplo | Criados se a tabela estiver vazia | Não são criados |
| CORS | Qualquer origem | Só as de `CORS_ORIGINS` |

Todas as variáveis estão descritas em [.env.example](.env.example). Para iniciar em produção:

```bash
export APP_ENV=production
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python app.py
```

Guarde os dois valores: trocar a `SECRET_KEY` invalida os tokens de login já emitidos. O comando acima usa o servidor de desenvolvimento do Flask. Para publicar, use um servidor WSGI apontando para `app:create_app()`.

## Credenciais

- **Token de login:** `POST /login` devolve o campo `token`. Envie-o como `Authorization: Bearer <token>`.
- **`ADMIN_TOKEN`:** vale como administrador em todas as rotas e é a única credencial aceita em `/admin/*`.

```bash
curl -X POST http://localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email": "<email>", "senha": "<senha>"}'
curl http://localhost:5000/usuarios/2 -H 'Authorization: Bearer <token>'
curl -X POST http://localhost:5000/admin/query -H 'Authorization: Bearer <ADMIN_TOKEN>' \
  -H 'Content-Type: application/json' -d '{"sql": "SELECT id, nome FROM produtos"}'
```

Senhas novas são gravadas com hash. Uma senha antiga em texto puro continua funcionando e é convertida no próximo login bem-sucedido do usuário. Para saber quantas ainda faltam:

```bash
sqlite3 loja.db "SELECT COUNT(*) FROM usuarios WHERE senha NOT LIKE 'scrypt:%'"
```

## Endpoints

O nível de acesso é exigido só em produção. Sem credencial válida a resposta é 401, e com credencial sem permissão é 403. As rotas `ADMIN_TOKEN` respondem sempre 403 sem ele.

| Método | Rota | Acesso |
|---|---|---|
| GET | `/` | Público |
| GET | `/health` | Público |
| GET | `/produtos` | Público |
| GET | `/produtos/busca` | Público |
| GET | `/produtos/<id>` | Público |
| POST | `/produtos` | Administrador |
| PUT | `/produtos/<id>` | Administrador |
| DELETE | `/produtos/<id>` | Administrador |
| GET | `/usuarios` | Administrador |
| GET | `/usuarios/<id>` | Próprio usuário ou administrador |
| POST | `/usuarios` | Público (cria apenas clientes) |
| POST | `/login` | Público |
| POST | `/pedidos` | Próprio usuário ou administrador |
| GET | `/pedidos` | Administrador |
| GET | `/pedidos/usuario/<id>` | Próprio usuário ou administrador |
| PUT | `/pedidos/<id>/status` | Administrador |
| GET | `/relatorios/vendas` | Administrador |
| POST | `/admin/query` | `ADMIN_TOKEN` (somente leitura, sem as senhas) |
| POST | `/admin/reset-db` | `ADMIN_TOKEN` |

## Estrutura

```
app.py              ponto de entrada
src/app.py          montagem da aplicação
src/config/         variáveis de ambiente
src/database/       conexão, transação, tabelas e dados de exemplo
src/models/         regras e acesso aos dados
src/controllers/    fluxo de cada caso de uso
src/routes/         rotas e formato das respostas
src/middlewares/    acesso, tokens e erros
src/services/       notificações (simuladas)
```
