# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

Requer **Node.js 22 ou mais recente**. O `sqlite3` 6 exige Node 20.17, mas a versão corrigida do `tar`, que ele usa na instalação e é fixada em `overrides` no `package.json`, exige Node 22.

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Modos de execução

A variável `APP_ENV` define o modo. Sem ela, vale o modo local.

| | Local (padrão) | Produção (`APP_ENV=production`) |
|---|---|---|
| Rotas administrativas | Respondem sem credencial | Exigem `ADMIN_TOKEN` |
| Sem `ADMIN_TOKEN` | Inicia normalmente | Não inicia e informa a variável que falta |
| Endereço | Somente `127.0.0.1` | `HOST`, com padrão `127.0.0.1` |
| Seeds | Cursos, usuário de demonstração, matrícula e pagamento | Somente os cursos |

```bash
APP_ENV=production ADMIN_TOKEN=<token> DATABASE_PATH=./lms.db npm start
```

Não use em produção um banco criado no modo local, porque ele contém o usuário de demonstração, com senha conhecida.

## Variáveis de ambiente

| Variável | Padrão | Uso |
|---|---|---|
| `APP_ENV` | `local` | `local` ou `production` |
| `ADMIN_TOKEN` | nenhum | Token das rotas administrativas. Obrigatório em produção |
| `PORT` | `3000` | Porta HTTP |
| `HOST` | `127.0.0.1` | Endereço de escuta, considerado só em produção |
| `DATABASE_PATH` | `:memory:` | Arquivo do banco SQLite |

O arquivo `.env` não é carregado automaticamente. Para usá-lo, copie `.env.example` e inicie com `node --env-file=.env src/app.js`.

## Endpoints

| Método | Rota | Acesso | Resposta de sucesso |
|---|---|---|---|
| POST | `/api/checkout` | Público | JSON |
| GET | `/api/admin/financial-report` | Administrador | JSON |
| DELETE | `/api/users/:id` | Administrador | Texto |

Em produção, as rotas de administrador exigem o cabeçalho `Authorization: Bearer <ADMIN_TOKEN>`. Sem o token, ou com um token errado, respondem 403. O projeto não tem login.

- **Exclusão de usuário:** apaga também as matrículas e os pagamentos dele, que saem do relatório financeiro. Responde 200 mesmo se o usuário não existir.
- **Pagamento:** é simulado. Cartões que começam com `4` são aprovados e os demais, recusados.

## Estrutura

```
src/
├── app.js          montagem da aplicação e inicialização
├── errors.js       erros de negócio
├── config/         variáveis de ambiente e log
├── database/       conexão, transações, tabelas e seeds
├── models/         dados e regras de negócio
├── services/       gateway de pagamento simulado
├── controllers/    fluxo de cada caso de uso
├── routes/         rotas, leitura da entrada e formato da resposta
└── middlewares/    acesso administrativo e tratamento de erros
```
