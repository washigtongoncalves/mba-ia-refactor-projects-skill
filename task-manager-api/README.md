# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`, refatorada para MVC.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo. **Rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

O seed **apaga os dados existentes** antes de gravar e se recusa a rodar em produção.

## Modos

O modo é escolhido por `APP_ENV`. Qualquer valor diferente dos dois abaixo impede a inicialização.

| | `local` (padrão) | `production` |
|---|---|---|
| Credencial nas rotas | Não exigida, com aviso no log | Exigida conforme a tabela de endpoints |
| Endereço | Sempre `127.0.0.1`, mesmo com `HOST` definida | `HOST`, com `127.0.0.1` como padrão |
| `SECRET_KEY` | Temporária, se não for definida | Obrigatória |
| `ADMIN_TOKEN` | Não usado | Obrigatório |
| Debug | Desligado, a menos que `DEBUG=true` | Sempre desligado |
| CORS | Qualquer origem | Só as origens de `CORS_ORIGINS` |

As variáveis podem vir do ambiente ou de um arquivo `.env`. Use o `.env.example` como modelo.

> O endereço `127.0.0.1` do modo local vale para `python app.py`. Com `flask run` ou um servidor WSGI, quem define o endereço é o comando. Não publique a API sem `APP_ENV=production`.

Em produção, prefira um servidor WSGI apontando para a fábrica `app:create_app()`, no lugar do servidor de desenvolvimento do Flask.

## Credenciais em produção

- **Usuário:** `POST /login` devolve um `token`, válido por 24 horas. Envie-o como `Authorization: Bearer <token>`. O token deixa de valer se a conta for apagada ou desativada.
- **Administrador:** um usuário com `role` `admin` ou o próprio `ADMIN_TOKEN`, enviado como `Authorization: Bearer <ADMIN_TOKEN>`. Use o `ADMIN_TOKEN` para criar o primeiro administrador.

O papel `manager` tem as mesmas permissões de `user`. Sem credencial válida a resposta é 401, e sem permissão é 403.

## Endpoints

| Método | Rota | Acesso em produção |
|---|---|---|
| GET | `/` | Público |
| GET | `/health` | Público |
| POST | `/login` | Público |
| POST | `/users` | Público. Só um administrador define `role` diferente de `user` |
| GET | `/tasks` | Autenticado |
| GET | `/tasks/<id>` | Autenticado |
| POST | `/tasks` | Autenticado |
| PUT | `/tasks/<id>` | Autenticado |
| DELETE | `/tasks/<id>` | Autenticado |
| GET | `/tasks/search` | Autenticado. Filtros: `q`, `status`, `priority`, `user_id` |
| GET | `/tasks/stats` | Autenticado |
| GET | `/reports/summary` | Autenticado |
| GET | `/categories` | Autenticado |
| GET | `/users/<id>` | Próprio usuário ou Administrador |
| PUT | `/users/<id>` | Próprio usuário ou Administrador. Só um administrador altera `role` e `active` |
| GET | `/users/<id>/tasks` | Próprio usuário ou Administrador |
| GET | `/reports/user/<id>` | Próprio usuário ou Administrador |
| GET | `/users` | Administrador |
| DELETE | `/users/<id>` | Administrador. Apaga também as tasks do usuário |
| POST | `/categories` | Administrador |
| PUT | `/categories/<id>` | Administrador |
| DELETE | `/categories/<id>` | Administrador |

## Estrutura

```
app.py          monta a aplicação (create_app) e inicia o servidor
seed.py         dados de demonstração
database.py     conexão, transações e preparação do banco
config/         leitura e validação do ambiente
models/         tabelas, regras, consultas e indicadores
controllers/    fluxo de cada caso de uso
routes/         URLs, entrada HTTP e nível de acesso
views/          campos de cada resposta
validators/     regras de entrada, comuns à criação e à atualização
middlewares/    controle de acesso e tratamento de erros
utils/          data atual e tokens assinados
```
