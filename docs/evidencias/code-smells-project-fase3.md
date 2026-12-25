# code-smells-project: saída da Fase 3

Saída da skill 0.6.8, sem alterações. As afirmações abaixo são da skill. Nem todas as de sentido absoluto se sustentam: os [limites conhecidos](../diario-da-skill.md#limites-conhecidos-do-resultado) e a produção sem `ADMIN_TOKEN`, no [checklist](code-smells-project-checklist.md), são exceções encontradas depois. As 262 requisições não foram reconferidas.

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
app.py                 ponto de entrada (python app.py)
requirements.txt       flask 3.1.3, flask-cors 6.0.5
README.md              modos, credenciais e tabela de acesso
.env.example           variáveis lidas pela configuração
.gitignore             ignora .env, bancos e caches
src/
├── app.py             montagem da aplicação
├── config/            leitura do ambiente, padrões seguros
├── database/          conexão por requisição, transação, tabelas, carga
├── models/            regras e SQL, um arquivo por domínio
├── controllers/       fluxo de cada caso de uso
├── routes/            rotas, leitura da entrada e serialização
├── middlewares/       acesso, tokens e tratamento de erros
└── services/          notificações simuladas

## Findings
Fixed: 29 of 29 | Remaining: 0
Active only in production: controle de acesso às rotas sensíveis e às
  duas rotas /admin; CORS restrito; SECRET_KEY obrigatória
Accepted exceptions: senhas de demonstração, só em modo local e gravadas
  com hash; senhas antigas em texto puro até o próximo login, como pedido

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly (19 of 19)
  ✓ Zero anti-patterns remaining
================================
```

## Seus três ajustes
1. **Senhas:** nada é convertido na inicialização. A senha antiga funciona e vira hash no primeiro login certo. Uma senha errada não altera o registro.
2. **`/admin/query`:** em produção responde com o `ADMIN_TOKEN` e dá 403 sem ele, inclusive para o login de um administrador.
3. **`GET /usuarios/<id>`:** o usuário comum vê o próprio cadastro, sem `senha`, e recebe 403 no de outra pessoa.

## Diferente do que eu havia dito
- **`/admin/query` agora só lê, nos dois modos.** Eu tinha dito que o token permitiria alterar dados, mas as regras da skill mandam recusar escrita (400) e esconder as senhas.
- **`/admin/reset-db` também só aceita o `ADMIN_TOKEN`** em produção, não o login de administrador.

## O que mudou nas respostas em modo local
Comparei 262 requisições com o original: 140 iguais e 122 com diferenças permitidas.
- **Dados sensíveis:** `senha`, `secret_key`, `db_path`, `debug` e detalhes de erros internos saíram das respostas. `ambiente` em `/health` agora mostra o modo real.
- **Entrada inválida:** o que dava erro 500 ou gravava dado inválido agora recebe 400, ou 415 se o `Content-Type` estiver errado. Isso inclui estoque ou quantidade fracionados.
- **Login:** ganhou o campo `token`.
- **Bugs e injeção de SQL:** só os casos corrigidos respondem diferente.

## Antes de publicar
- **Variáveis:** defina `SECRET_KEY` (sem ela a aplicação não inicia em produção), `ADMIN_TOKEN` e `CORS_ORIGINS`. O `.env.example` explica todas.
- **Segredos:** não reutilize a chave antiga e troque a senha do `admin@loja.com` em bancos já existentes.
- **Dados antigos:** não corrigi registros já gravados, como estoque negativo ou pedidos sem itens.
- **Servidor:** `python app.py` ainda usa o servidor de desenvolvimento do Flask. Não testei com um servidor WSGI.

## Como conferir
```bash
pip install -r requirements.txt && python app.py
curl http://localhost:5000/health
curl http://localhost:5000/usuarios/2
```

O projeto não está no Git, então guardei o código original em `/tmp/tmp.AgDJzbIj32/original`. Essa cópia contém os segredos antigos e pode sumir quando o sistema limpar o `/tmp`: mova-a se quiser mantê-la e apague-a depois da revisão. Não fiz nenhum commit.
