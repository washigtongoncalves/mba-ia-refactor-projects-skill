# Execução em detalhe

Complemento da seção [Como Executar](../../README.md#como-executar) do README: Produção, comandos em bloco único, repetição da refatoração e comparação com o original. Os termos em maiúsculas, como Rotas Sensíveis, estão no [glossário](../../GLOSSARY.md).

## Os dois modos

| | Execução Local (padrão) | Produção (`APP_ENV=production`) |
|---|---|---|
| Rotas Sensíveis | respondem sem credencial | exigem credencial |
| Endereço | só `127.0.0.1` | `HOST`, com padrão `127.0.0.1` |
| Usuários de demonstração | criados (no projeto 3, pelo `seed.py`) | não são criados |

| | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Credencial | token do login ou `ADMIN_TOKEN` | `ADMIN_TOKEN` (não há login) | token do login ou `ADMIN_TOKEN` |
| Obrigatório para iniciar em Produção | `SECRET_KEY` | `ADMIN_TOKEN` | `SECRET_KEY` e `ADMIN_TOKEN` |
| Sem `ADMIN_TOKEN` em Produção | **inicia**; `/admin/*` sempre 403 e, em banco novo, sem como criar um administrador | não inicia | não inicia |
| `APP_ENV` desconhecido, como `prod` | cai no modo local, com aviso | cai no modo local, com aviso | **não inicia** |

O `ADMIN_TOKEN` é um segredo que você gera e passa à aplicação. Envie-o como `Authorization: Bearer <token>`. Os tokens de login vêm do `POST /login`. No projeto 1, `/admin/*` aceita apenas o `ADMIN_TOKEN`, e não o login de um administrador.

Os blocos abaixo partem da raiz do repositório, rodam em um só terminal e encerram o servidor com `kill %%`. O log vai para um arquivo em `/tmp`; no final, apague com `rm -f /tmp/refactor-arch-p[123]-*.log`. Prefira estes blocos aos READMEs das pastas, que não criam o ambiente virtual do Python nem separam o banco de Produção nos projetos 1 e 3.

Os blocos supõem as portas 5000 (projetos 1 e 3) e 3000 (projeto 2) livres; se não estiverem, defina `PORT` e troque a porta nas URLs. As respostas de Produção valem para um banco novo: para repetir o teste, apague antes `code-smells-project/loja-producao.db` ou `task-manager-api/instance/tasks-producao.db`.

## Projeto 1: instalar e rodar

Instalar e rodar na Execução Local. A carga inicial acontece na primeira inicialização.

```bash
cd code-smells-project
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py > /tmp/refactor-arch-p1-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/usuarios
kill %%; wait
```

As duas chamadas respondem 200, sem credencial.

Produção, com banco separado:

```bash
export APP_ENV=production DATABASE_PATH=loja-producao.db
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python app.py > /tmp/refactor-arch-p1-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/usuarios
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" http://127.0.0.1:5000/usuarios
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:5000/usuarios -H 'Content-Type: application/json' -d '{"nome":"Ana","email":"ana@exemplo.com","senha":"uma-senha-de-teste"}'
TOKEN="$(curl -s -X POST http://127.0.0.1:5000/login -H 'Content-Type: application/json' -d '{"email":"ana@exemplo.com","senha":"uma-senha-de-teste"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')"
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/usuarios/1
kill %%; wait
unset APP_ENV DATABASE_PATH SECRET_KEY ADMIN_TOKEN TOKEN
deactivate
cd ..
```

Em um banco novo: `/health` 200; `/usuarios` sem credencial 401 e com `ADMIN_TOKEN` 200; cadastro 201; o usuário comum lê o próprio cadastro, `/usuarios/1`, com 200.

## Projeto 2: instalar e rodar

Execução Local. O banco fica em memória e é carregado a cada início. O `set -m` só faz diferença em um script: com ele, o `kill` encerra também o `node` iniciado pelo `npm`.

```bash
set -m
cd ecommerce-api-legacy
npm install
npm start > /tmp/refactor-arch-p2-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:3000/api/checkout -H 'Content-Type: application/json' -d '{"usr":"Ana","eml":"ana@exemplo.com","pwd":"uma-senha-de-teste","c_id":2,"card":"4111222233334444"}'
kill %%; wait
```

As duas chamadas respondem 200. O pagamento é simulado: cartão que começa com `4` é aprovado.

Produção:

```bash
set -m
export ADMIN_TOKEN="$(node -e "console.log(require('crypto').randomBytes(32).toString('hex'))")"
APP_ENV=production npm start > /tmp/refactor-arch-p2-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" http://127.0.0.1:3000/api/admin/financial-report
curl -s -w ' -> %{http_code}\n' -X POST http://127.0.0.1:3000/api/checkout -H 'Content-Type: application/json' -d '{"usr":"Ana","eml":"ana@exemplo.com","pwd":"uma-senha-de-teste","c_id":2,"card":"4111222233334444"}'
kill %%; wait
unset ADMIN_TOKEN
cd ..
```

O relatório responde 403 sem token e 200 com ele; o checkout é público e responde 200. Para guardar os dados em Produção, defina `DATABASE_PATH` com um arquivo novo.

## Projeto 3: instalar e rodar

Execução Local. **O `seed.py` apaga os dados do banco** antes de gravar.

```bash
cd task-manager-api
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py > /tmp/refactor-arch-p3-local.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/users
kill %%; wait
```

As duas chamadas respondem 200, sem credencial.

Produção, com banco separado (fica em `instance/`). O `ADMIN_TOKEN` cria o primeiro administrador:

```bash
export APP_ENV=production DATABASE_URL=sqlite:///tasks-producao.db
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
python app.py > /tmp/refactor-arch-p3-producao.log 2>&1 &
curl -s --retry 10 --retry-delay 1 --retry-connrefused -w ' -> %{http_code}\n' http://127.0.0.1:5000/health
curl -s -w ' -> %{http_code}\n' http://127.0.0.1:5000/users
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $ADMIN_TOKEN" -X POST http://127.0.0.1:5000/users -H 'Content-Type: application/json' -d '{"name":"Ana","email":"ana@exemplo.com","password":"uma-senha-de-teste","role":"admin"}'
TOKEN="$(curl -s -X POST http://127.0.0.1:5000/login -H 'Content-Type: application/json' -d '{"email":"ana@exemplo.com","password":"uma-senha-de-teste"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["token"])')"
curl -s -w ' -> %{http_code}\n' -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/users
kill %%; wait
unset APP_ENV DATABASE_URL SECRET_KEY ADMIN_TOKEN TOKEN
deactivate
cd ..
```

Em um banco novo: `/health` 200; `/users` sem credencial 401; cadastro do administrador 201; `/users` com o token dele 200.

## Repetir a refatoração

O código deste repositório já está refatorado. Para repetir, restaure o original de um projeto, mantendo a skill.

> [!CAUTION]
> Os comandos abaixo **descartam as alterações locais** da pasta do projeto, fora de `.claude`, e **apagam os arquivos não versionados ou ignorados** dela, como `.env`, bancos, `.venv` e `node_modules`. Rode-os na raiz do repositório. O código original fica preparado no índice do Git: não faça commit por engano.

```bash
P=code-smells-project
git restore --source=6d1ce62 --staged --worktree -- "$P" ":(exclude)$P/.claude"
git clean -fdx -e .claude -- "$P"
```

Troque `P` por `ecommerce-api-legacy` ou `task-manager-api` para os outros. Para conferir, o primeiro comando não deve mostrar nada (a pasta é a do original) e o segundo também não (a skill não mudou):

```bash
git diff --stat 6d1ce62 -- "$P" ":(exclude)$P/.claude"
git diff --stat HEAD -- "$P/.claude"
```

Depois, execute a skill:

```bash
cd "$P"
claude "/refactor-arch"
```

- Em uma pasta nova, o Claude Code pergunta se você confia nela. Conforme o modo de permissão, ele também pede permissão para comandos: na auditoria, aprove os de leitura e as consultas de vulnerabilidade. Se forem negados, o relatório pode sair incompleto sem avisar.
- A skill para em `[y/n]`. Responda `n` para sair sem alterar arquivos, ou `y` para a Fase 3, que instala dependências em pasta temporária, roda a aplicação e altera o projeto. Revise o resultado antes de fazer commit.
- As execuções registradas usaram o modo não interativo (`claude -p`), com `claude-opus-5-6` e esforço `high`, em cópias isoladas só com a pasta do projeto e sem memória persistente. Auditoria em `acceptEdits`, com `--allowedTools WebSearch WebFetch` (e consultas à OSV e ao PyPI no projeto 3); a Fase 3 rodou em `auto`.
- Rodando dentro do clone, a skill tem acesso ao restante do repositório e do Git. Para isolar como nas execuções registradas, copie a pasta do projeto para fora do clone e rode lá.

**O que foi testado neste caminho** ([registro no diário](../diario-da-skill.md#caminho-do-leitor-2026-12-25); 2026-12-25, clone novo, Claude Code 2.1.358, `claude-opus-5-6` com a configuração de usuário do autor, em modo de permissão `auto`):

- restauração nos três projetos: a pasta ficou igual à do `6d1ce62` fora de `.claude`, a skill não mudou e a volta deixou o `git status` limpo;
- `claude "/refactor-arch"` no projeto 2 restaurado: Fases 1 e 2, com 17 achados (4 CRITICAL, 6 HIGH, 3 MEDIUM, 4 LOW), parada em `[y/n]` e, com a resposta `n`, nenhum arquivo alterado.

Não foram testados de novo a Fase 3 nem a auditoria dos projetos 1 e 3. Os níveis do projeto 2 diferem do relatório salvo (4, 7, 3, 3), porque o resultado varia entre execuções.

Para voltar ao código refatorado, saia do Claude Code, suba à raiz (`cd ..`) e rode, no mesmo terminal (os mesmos avisos valem):

```bash
git restore --source=HEAD --staged --worktree -- "$P" ":(exclude)$P/.claude"
git clean -fdx -e .claude -- "$P"
```

## Como validar

**1. Chamadas e códigos.** Os blocos de instalação acima mostram os status esperados nos dois modos.

**2. Endereço local.** Com um servidor em Execução Local no ar, a porta deve aparecer apenas em `127.0.0.1` (Linux):

```bash
ss -ltn | grep -E ':(5000|3000) '
```

**3. Comparar com o original.** O comparador da skill grava as respostas do original duas vezes e as confronta com as do código atual. O exemplo usa o projeto 2, cujo banco em memória recomeça a cada início. Rode na raiz, com o código refatorado e a porta 3000 livre.

> [!WARNING]
> O original escuta em todas as interfaces, sem autenticação, e usa dependências com vulnerabilidades. Rode-o apenas em uma rede de confiança.

```bash
RAIZ="$PWD"
COMPARA="$(mktemp -d)"
git worktree add --detach "$COMPARA/original" 6d1ce62
(cd "$COMPARA/original/ecommerce-api-legacy" && npm install)
(cd ecommerce-api-legacy && npm install)
cat > "$COMPARA/requisicoes.json" <<'EOF'
[
  {"name": "compra aprovada", "method": "POST", "path": "/api/checkout",
   "json": {"usr": "Ana", "eml": "ana@exemplo.com", "pwd": "uma-senha-de-teste", "c_id": 2, "card": "4111222233334444"}},
  {"name": "compra recusada", "method": "POST", "path": "/api/checkout",
   "json": {"usr": "Bia", "eml": "bia@exemplo.com", "pwd": "uma-senha-de-teste", "c_id": 1, "card": "5111222233334444"}},
  {"name": "relatorio", "method": "GET", "path": "/api/admin/financial-report"},
  {"name": "exclusao", "method": "DELETE", "path": "/api/users/1"}
]
EOF
grava() {
  (cd "$1" && exec node src/app.js > "$COMPARA/app.log" 2>&1) &
  sleep 2
  python3 "$RAIZ/ecommerce-api-legacy/.claude/skills/refactor-arch/scripts/http_contract.py" record "$COMPARA/requisicoes.json" http://127.0.0.1:3000 "$COMPARA/$2"
  kill %%; wait
}
grava "$COMPARA/original/ecommerce-api-legacy" original-1.json
grava "$COMPARA/original/ecommerce-api-legacy" original-2.json
grava "$RAIZ/ecommerce-api-legacy" refatorado.json
echo '{"exclusao": "Bug Funcional corrigido: a mensagem descrevia o defeito", "relatorio": "a ordem dos cursos variava e agora é fixa"}' > "$COMPARA/permitidas.json"
python3 ecommerce-api-legacy/.claude/skills/refactor-arch/scripts/http_contract.py compare "$COMPARA/original-1.json" "$COMPARA/original-2.json" "$COMPARA/refatorado.json" --allowed "$COMPARA/permitidas.json"
git worktree remove --force "$COMPARA/original"
rm -r "$COMPARA"
```

A mensagem da exclusão sempre muda. A ordem dos cursos no relatório pode mudar ou não, porque no original ela varia. As duas estão justificadas, e o comando `compare` termina com `0 not explained`. Este é um exemplo com quatro requisições, e não a conferência completa.

**4. Checklist.** Compare o resultado com os [checklists preenchidos](../../README.md#checklist-de-validação) e com o [guia de validação da skill](../../code-smells-project/.claude/skills/refactor-arch/references/validation-guide.md).
