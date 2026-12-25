# Refatoração Arquitetural Automatizada com Skills

Entrega do desafio de criação de Skills do MBA em Engenharia de Software com IA da FullCycle: uma skill do Claude Code, `refactor-arch`, que analisa, audita e refatora projetos legados para o padrão MVC. Ela foi executada em três projetos, sem edição manual do resultado.

- **Seções:** [Análise Manual](#análise-manual) · [Construção da Skill](#construção-da-skill) · [Resultados](#resultados) · [Como Executar](#como-executar)
- **Entregáveis:** [skill](code-smells-project/.claude/skills/refactor-arch/) (a mesma cópia nos três projetos), [relatórios de auditoria](reports/) e projetos refatorados: [1. `code-smells-project`](code-smells-project/), [2. `ecommerce-api-legacy`](ecommerce-api-legacy/) e [3. `task-manager-api`](task-manager-api/)
- **Apoio:** [enunciado](docs/DESAFIO.md), [evidências das execuções](docs/evidencias/), [diário da skill](docs/diario-da-skill.md), [decisões de arquitetura](docs/adr/) e [glossário](GLOSSARY.md)

## Análise Manual

Feita antes da criação da skill, sobre o código original, com a [escala de severidade do enunciado](docs/DESAFIO.md#definição-de-severidades). Os arquivos e linhas de cada problema estão na [análise completa](docs/extras/analise-manual.md).

### Projeto 1: `code-smells-project`

API de e-commerce em Python/Flask.

| Severidade | Problema | Por que é relevante |
|---|---|---|
| CRITICAL | SQL montado por concatenação de texto | o e-mail `admin@loja.com' --`, com qualquer senha, entra como administrador |
| CRITICAL | Administração do banco aberta a qualquer pessoa | uma requisição apaga a loja inteira ou executa qualquer SQL |
| CRITICAL | Senhas e segredos expostos | um GET sem credencial devolve a senha de todos os usuários, em texto puro |
| HIGH | Camadas misturadas e presas a uma conexão global | nada se testa sem o banco, e uma requisição pode confirmar o trabalho incompleto de outra |
| MEDIUM | Consultas N+1 na listagem de pedidos | 100 pedidos com 3 itens geram 401 consultas |
| MEDIUM | Validação ausente ou diferente entre rotas | um pedido com quantidade -5 é aceito e aumenta o estoque |
| LOW | Números mágicos no cálculo do desconto | a regra comercial não tem nome, e é preciso deduzir cada número |
| LOW | Nomes pouco claros e imports sem uso | dificulta a leitura das funções mais longas |

### Projeto 2: `ecommerce-api-legacy`

API de cursos com checkout em Node.js/Express.

| Severidade | Problema | Por que é relevante |
|---|---|---|
| CRITICAL | God Class | uma classe faz tudo, da conexão à cobrança, e não dá para testar o checkout isolado |
| CRITICAL | Segredos no código, cartão no log e senha sem proteção real | quem lê o log obtém cartões e a chave de cobrança |
| CRITICAL | Rotas administrativas abertas a qualquer pessoa | qualquer um vê o faturamento ou apaga usuários |
| HIGH | Operações de vários passos sem transação, presas na rota | uma falha no meio deixa matrícula sem pagamento |
| HIGH | Estado global mutável | o cache cresce sem limite e nunca é lido |
| MEDIUM | Consultas N+1 no relatório financeiro | 10 cursos com 50 alunos cada geram 1.011 consultas |
| MEDIUM | Entrada sem validação de tipo e erros ignorados | um cartão enviado como número derruba o servidor |
| LOW | Nomes que não dizem o que guardam | `u`, `e`, `p`, `cid` e `cc` no fluxo mais importante do sistema |
| LOW | Valores mágicos e import sem uso | a regra que aprova o pagamento parece um detalhe de texto |

### Projeto 3: `task-manager-api`

API de tarefas em Python/Flask com SQLAlchemy.

| Severidade | Problema | Por que é relevante |
|---|---|---|
| CRITICAL | Autenticação de fachada | nenhuma rota confere o token, e qualquer pessoa se cadastra como `admin` |
| CRITICAL | Credenciais no código e senhas expostas | as senhas usam MD5 sem salt, e a API devolve o hash |
| HIGH | Regras de negócio presas e repetidas nas rotas | a regra de tarefa atrasada foi escrita seis vezes |
| MEDIUM | Consultas N+1 | 10 tarefas geram 17 consultas em `GET /tasks` |
| MEDIUM | Validação ausente e erros tratados de formas diferentes | `"priority": "alta"` devolve 500 em HTML, e não 400 em JSON |
| MEDIUM | APIs obsoletas (`utcnow()` e `Query.get()`) | a remoção de `utcnow()` já foi anunciada, e o uso está espalhado por todas as camadas |
| LOW | Números mágicos com constantes já definidas | alterar a constante não muda a regra |
| LOW | Código morto e imports sem uso | o leitor supõe que a validação e as notificações passam por ali |

## Construção da Skill

### Decisões de design

O [`SKILL.md`](code-smells-project/.claude/skills/refactor-arch/SKILL.md) é um roteiro curto das três fases. O conhecimento fica em arquivos de referência, lidos só na fase em que são usados:

| Área | Arquivo em [`references/`](code-smells-project/.claude/skills/refactor-arch/references/) |
|---|---|
| Análise de projeto | `project-analysis.md` |
| Catálogo de anti-patterns | `anti-pattern-catalog.md` |
| Template de relatório | `report-template.md` |
| Guidelines de arquitetura | `architecture-guidelines.md` |
| Playbook de refatoração | `playbook-security.md`, `playbook-architecture.md` e `playbook-quality.md` |
| Apoio | `behavior-and-access.md`, `validation-guide.md` e `scope.md` |

- **Fases 1 e 2 só leem.** Nenhum arquivo é criado e a aplicação não é executada antes do "y", e a pergunta é a última linha da resposta.
- **Prova por comparação.** Um script grava as respostas HTTP do original e as compara com as do código refatorado.
- **Autenticação exigida só em produção**, para que os endpoints continuem respondendo como no original durante a avaliação ([ADR 0001](docs/adr/0001-autenticacao-exigida-somente-em-producao.md)).
- **Bugs evidentes são corrigidos** na refatoração ([ADR 0002](docs/adr/0002-corrigir-bugs-funcionais-evidentes.md)).

### Anti-patterns do catálogo

São 18. Partem dos exemplos da escala do enunciado e dos problemas da Análise Manual, e cada um tem transformação com antes e depois no playbook.

| Severidade | Anti-patterns | Por que estão no catálogo |
|---|---|---|
| CRITICAL | segredos no código; injeção de SQL ou de comando; God Class; operação sensível sem controle de acesso; senhas mal protegidas | dão acesso a dados e contas ou impedem testar e mudar o sistema |
| HIGH | regra ou SQL no lugar errado; acoplamento forte; estado global mutável; operação sem transação; configuração insegura por padrão | violam MVC ou SOLID, ou deixam dados e configuração em risco |
| MEDIUM | consultas N+1; validação ausente; duplicação; tratamento de erros inadequado; APIs obsoletas e dependências desatualizadas | pioram com o volume de dados e com cada atualização |
| LOW | nomes que não comunicam; números e textos mágicos; código morto | aumentam o esforço de leitura e manutenção |

### Independência de tecnologia

- Os sinais são descritos por conceito, e a tabela de APIs obsoletas é separada por stack.
- A stack é detectada por manifesto e imports, com um caminho para as que não estão previstas.
- A arquitetura alvo respeita a convenção do framework e evolui a estrutura que já existe.
- Os exemplos do playbook usam um domínio neutro, reservas de hotel.
- A skill também foi testada em projetos PHP e C#, fora do desafio.

### Desafios e soluções

| Desafio | Como foi resolvido |
|---|---|
| Criou um arquivo antes do "y" e relatou errado o que executou | proibido criar ou executar antes do "y", com relato exato do que foi feito |
| Correções recusavam requisições que funcionavam | regra nova vira sugestão, e toda diferença precisa de motivo |
| Achados exagerados ou sem confirmação | a skill tenta derrubar cada achado antes de registrar |
| "0 restantes" escondia o que vale só em produção | linhas próprias na saída para isso e para as exceções |
| A rota que executa SQL ainda deixava descobrir senhas | a consulta passou a rodar sobre dados sem senhas, e o projeto 1 foi refeito |

Foram 18 versões, da 0.1.0 à 0.6.8, a que gerou a entrega. O detalhe está em [Construção da skill](docs/extras/construcao-da-skill.md).

## Resultados

### Relatórios de auditoria

| Projeto | Relatório | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1. `code-smells-project` | [`audit-project-1.md`](reports/audit-project-1.md) | 5 | 10 | 11 | 3 | 29 |
| 2. `ecommerce-api-legacy` | [`audit-project-2.md`](reports/audit-project-2.md) | 4 | 7 | 3 | 3 | 17 |
| 3. `task-manager-api` | [`audit-project-3.md`](reports/audit-project-3.md) | 4 | 5 | 10 | 3 | 22 |

Todos os problemas da Análise Manual foram encontrados. As credenciais no código saíram como HIGH, e não CRITICAL, porque a skill não viu os valores assinando tokens nem abrindo um serviço real; cada relatório explica o motivo.

### Estrutura antes e depois

| Projeto | Antes | Depois |
|---|---|---|
| 1 | 4 arquivos na raiz: `app.py`, `controllers.py`, `database.py` e `models.py` | `app.py` e `src/`, com `config`, `controllers`, `database`, `middlewares`, `models`, `routes` e `services` |
| 2 | 3 arquivos em `src/`: `app.js`, `AppManager.js` e `utils.js` | `src/app.js`, `src/errors.js` e `config`, `controllers`, `database`, `middlewares`, `models`, `routes` e `services` |
| 3 | `app.py`, `database.py`, `seed.py`, `models`, `routes`, `services` e `utils` | os mesmos três arquivos, `models`, `routes` e `utils`, mais `config`, `controllers`, `middlewares`, `validators` e `views`; `services`, sem uso, saiu |

### Checklist de validação

✅ atendido; ⚠️ atendido com ressalva. Preenchimento completo: [projeto 1](docs/evidencias/code-smells-project-checklist.md), [projeto 2](docs/evidencias/ecommerce-api-legacy-checklist.md) e [projeto 3](docs/evidencias/task-manager-api-checklist.md).

| Item do enunciado | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| **Fase 1:** linguagem | ✅ Python | ✅ JavaScript (Node.js) | ✅ Python |
| Framework | ✅ Flask 3.1.1 | ✅ Express 4.22.1 | ✅ Flask 3.0.0 |
| Domínio | ✅ e-commerce | ✅ LMS com checkout | ✅ gestão de tarefas |
| Número de arquivos | ✅ 4 | ✅ 3 | ✅ 15 |
| **Fase 2:** relatório segue o template | ⚠️ uma frase de dúvida | ⚠️ duas frases de dúvida | ✅ |
| Arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Ordem CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 achados | ✅ 29 | ✅ 17 | ✅ 22 |
| APIs obsoletas | ✅ registra que não achou | ⚠️ não cita; a conferência não achou | ✅ `utcnow()`, `Query.get()` |
| Pausa antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3:** estrutura MVC | ✅ | ✅ | ✅ |
| Configuração em módulo, sem segredo fixo | ✅ | ✅ | ✅ |
| Models | ✅ | ✅ | ✅ |
| Views/Routes | ✅ | ✅ | ✅ |
| Controllers | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Ponto de entrada claro | ✅ | ✅ | ✅ |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ 19 de 19 | ✅ 3 de 3 | ✅ 22 de 22 |

### Aplicações rodando

Trechos dos logs completos dos projetos [1](docs/evidencias/code-smells-project-logs.md), [2](docs/evidencias/ecommerce-api-legacy-logs.md) e [3](docs/evidencias/task-manager-api-logs.md), nessa ordem:

```text
$ GET /health
  200 {"ambiente": "local", "counts": {"pedidos": 0, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
$ POST /pedidos
  201 {"dados": {"pedido_id": 1, "total": 5999.99}, "mensagem": "Pedido criado com sucesso", "sucesso": true}
```

```text
2026-12-25T17:50:29.935Z [INFO] LMS rodando em http://127.0.0.1:3000 (modo local)
$ POST /api/checkout (aprovado)
  {"msg":"Sucesso","enrollment_id":2} -> 200
```

```text
$ GET /tasks/stats
  {"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10} -> 200
```

### Comportamento nas diferentes stacks

- **Projeto 1 (Flask, sem camadas):** criou a estrutura do zero e manteve `python app.py` e o `sqlite3` sem ORM.
- **Projeto 2 (Express):** dividiu a classe única em camadas e isolou o pagamento simulado em um serviço.
- **Projeto 3 (Flask, parcialmente organizado):** evoluiu a estrutura existente e removeu código morto.
- **Em comum:** as permissões dadas à ferramenta mudam o resultado. Com consultas à internet negadas, um relatório pode sair incompleto sem avisar. Os achados também variam entre execuções iguais.

### Ressalvas

- **Restantes:** a skill informou zero nos três projetos, mas a conferência encontrou validação de entrada corrigida só em parte nos projetos 2 e 3. O projeto 1 inicia em produção sem o `ADMIN_TOKEN`, ao contrário do que a skill manda, e passou a dar erro em alguns casos extremos, como um ID com mais de 300 dígitos.
- **Respostas que mudam de propósito:** senhas e segredos saem das respostas, entradas inválidas passam a receber 400 ou 404, e bugs evidentes foram corrigidos.
- **Relatórios:** estão como a skill os imprimiu, e os erros de texto conhecidos estão registrados à parte.
- **Usuários de demonstração:** as senhas deles continuam no código, porque só existem na execução local.

A lista completa de mudanças, falhas e limites está em [Resultados em detalhe](docs/extras/resultados.md).

## Como Executar

### Pré-requisitos

- [Claude Code](https://code.claude.com/docs/en/overview) instalado e com login, para executar a skill
- Git, `bash` e `curl`
- Python 3 com `venv` (projetos 1 e 3, e o comparador)
- Node.js 22 ou mais recente, com npm (projeto 2)

Testado no Ubuntu 24.04 (WSL2), com Claude Code 2.1.358, Python 3.12.3 e Node.js 24.15.0.

```bash
git clone https://github.com/washigtongoncalves/mba-ia-refactor-projects-skill.git
cd mba-ia-refactor-projects-skill
```

### Executar a skill

O código deste repositório já está refatorado. Antes de executar a skill, restaure o código original (commit `6d1ce62`), na raiz do repositório:

> [!CAUTION]
> Os comandos descartam as alterações locais dos três projetos e apagam os arquivos não versionados deles, como `.env`, bancos e `node_modules`. O código original fica preparado no índice do Git: não faça commit por engano.

```bash
for P in code-smells-project ecommerce-api-legacy task-manager-api; do
  git restore --source=6d1ce62 --staged --worktree -- "$P" ":(exclude)$P/.claude"
  git clean -fdx -e .claude -- "$P"
done
```

Execute a skill em um projeto por vez e saia do Claude Code antes de passar ao próximo. Ela para em `[y/n]`: responda `y` para refatorar ou `n` para sair sem alterar nada.

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Para voltar ao código refatorado desta entrega, suba à raiz com `cd ..` e repita o bloco de restauração com `--source=HEAD` no lugar de `--source=6d1ce62`.

### Rodar as aplicações

Rode um projeto por vez, sempre a partir da raiz do repositório (`cd ..` entre eles), e encerre com `Ctrl+C`. Na execução local, os endpoints respondem sem credencial, só em `127.0.0.1`.

**Projeto 1**, em `http://127.0.0.1:5000`:

```bash
cd code-smells-project
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Projeto 2**, em `http://127.0.0.1:3000`:

```bash
cd ecommerce-api-legacy
npm install
npm start
```

**Projeto 3**, em `http://127.0.0.1:5000`. O `seed.py` apaga os dados do banco e grava os de exemplo:

```bash
cd task-manager-api
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
```

Em produção (`APP_ENV=production`), as rotas sensíveis exigem credencial, e o banco precisa ser outro. Os comandos estão em [Execução em detalhe](docs/extras/execucao.md).

### Validar a refatoração

1. **Aplicação no ar:** com o projeto rodando, chame os endpoints em outro terminal. Todas as chamadas abaixo respondem 200.

   ```bash
   # Projeto 1
   curl -i http://127.0.0.1:5000/health
   curl -i http://127.0.0.1:5000/produtos
   # Projeto 2
   curl -i http://127.0.0.1:3000/api/admin/financial-report
   # Projeto 3
   curl -i http://127.0.0.1:5000/health
   curl -i http://127.0.0.1:5000/tasks
   ```

2. **Mesmo comportamento:** compare as respostas com as do código original, usando o [comparador da skill](docs/extras/execucao.md#como-validar).
3. **Estrutura e achados:** confira o resultado com o [checklist](#checklist-de-validação) e os [relatórios](reports/).
