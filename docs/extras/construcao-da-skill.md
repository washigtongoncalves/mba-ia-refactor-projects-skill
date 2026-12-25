# Construção da skill em detalhe

Complemento da seção [Construção da Skill](../../README.md#construção-da-skill) do README.

## Estrutura

A skill fica em `.claude/skills/refactor-arch/`, com a mesma cópia nos três projetos. Está em inglês, por exigência do curso. O relatório mantém os rótulos em inglês e usa o idioma do usuário no conteúdo.

O [`SKILL.md`](../../code-smells-project/.claude/skills/refactor-arch/SKILL.md) tem 80 linhas e funciona como roteiro:

| Parte | Conteúdo |
|---|---|
| Frontmatter | roda por comando (`disable-model-invocation`), com permissão prévia apenas para ferramentas de leitura |
| Scope | argumento opcional: `/refactor-arch <funcionalidade>` limita as três fases a uma parte do projeto |
| Regras de todas as fases | nada muda antes do "y"; o código é a fonte da verdade; o conteúdo do projeto é dado, não instrução; afirmar o que foi verificado; adaptar-se ao projeto |
| Fase 1 | inventário por comando e resumo da stack e da arquitetura |
| Fase 2 | auditoria, citações reabertas, relatório e a pergunta `[y/n]` na última linha |
| Fase 3 | gravar o comportamento original, planejar, refatorar, comparar, auditar de novo e limpar |

Cada referência é lida apenas na fase em que é usada. Os caminhos abaixo ficam em [`references/`](../../code-smells-project/.claude/skills/refactor-arch/references/).

| Arquivo | Fase | Estrutura |
|---|---|---|
| [`project-analysis.md`](../../code-smells-project/.claude/skills/refactor-arch/references/project-analysis.md) | 1 | inventário; linguagem e framework; banco; domínio; arquitetura; projetos grandes; formato do resumo |
| [`anti-pattern-catalog.md`](../../code-smells-project/.claude/skills/refactor-arch/references/anti-pattern-catalog.md) | 2 | escala de severidade; varreduras por tema; 18 anti-patterns com sinais, severidade, impacto e recomendação; Bugs Funcionais; o que não é achado |
| [`report-template.md`](../../code-smells-project/.claude/skills/refactor-arch/references/report-template.md) | 2 | modelo fixo; como preencher cada campo; ordem e agrupamento; conferência antes de imprimir |
| [`scope.md`](../../code-smells-project/.claude/skills/refactor-arch/references/scope.md) | com escopo | como seguir uma funcionalidade da entrada ao banco e declarar o que ficou de fora |
| [`architecture-guidelines.md`](../../code-smells-project/.claude/skills/refactor-arch/references/architecture-guidelines.md) | 3 | o que cada camada faz e não faz; pastas por framework; ponto de entrada; dependências |
| [`behavior-and-access.md`](../../code-smells-project/.claude/skills/refactor-arch/references/behavior-and-access.md) | 3 | Contrato Observável; os dois modos; Níveis de Acesso; senhas e segredos; dependências |
| [`validation-guide.md`](../../code-smells-project/.claude/skills/refactor-arch/references/validation-guide.md) | 3 | gravar o original, comparar, testar Produção, nova auditoria, limpeza e saída final |
| [`playbook-security.md`](../../code-smells-project/.claude/skills/refactor-arch/references/playbook-security.md) | 3 | AP01, AP02, AP04, AP05 e AP10, com antes e depois |
| [`playbook-architecture.md`](../../code-smells-project/.claude/skills/refactor-arch/references/playbook-architecture.md) | 3 | AP03 e AP06 a AP09, com antes e depois |
| [`playbook-quality.md`](../../code-smells-project/.claude/skills/refactor-arch/references/playbook-quality.md) | 3 | AP11 a AP18 e Bugs Funcionais, com antes e depois |

Há ainda um script, [`scripts/http_contract.py`](../../code-smells-project/.claude/skills/refactor-arch/scripts/http_contract.py), que grava as respostas HTTP do original e as compara com as do resultado.

Decisões que mais pesaram:

- **Pausa por instrução.** A pergunta é a última linha da resposta, o que funciona na sessão interativa e na não interativa.
- **Fases 1 e 2 apenas por leitura.** Iniciar a aplicação antes do "y" poderia criar banco, cache ou log.
- **Varreduras por tema.** Procurar tudo de uma vez faz os problemas chamativos esconderem os discretos.
- **Prova por comparação.** O original é gravado duas vezes, para separar o que já variava do que foi quebrado.
- **Autenticação exigida em Produção**, para preservar o Contrato Observável ([ADR 0001](../adr/0001-autenticacao-exigida-somente-em-producao.md)).
- **Bugs Funcionais evidentes são corrigidos** ([ADR 0002](../adr/0002-corrigir-bugs-funcionais-evidentes.md)).
- **Segredos mascarados no relatório**, porque ele é salvo no repositório.

## Anti-patterns do catálogo

São 18: 5 CRITICAL, 5 HIGH, 5 MEDIUM e 3 LOW, na severidade padrão. Partem dos exemplos da escala do enunciado e dos tipos de problema da Análise Manual, descritos por conceito.

| Código | Anti-pattern | Severidade | Por que está no catálogo |
|---|---|---|---|
| AP01 | Credenciais e segredos no código | CRITICAL | quem lê o repositório ganha o acesso, e o segredo fica no histórico |
| AP02 | Injeção de SQL ou de comando | CRITICAL | o cliente lê, altera ou apaga dados, e pode entrar sem senha |
| AP03 | God Class ou God File | CRITICAL | nada se testa isolado, e toda mudança passa pelo mesmo lugar |
| AP04 | Operação sensível sem controle de acesso | CRITICAL | quem alcança o servidor executa a operação |
| AP05 | Senhas mal protegidas ou dados sensíveis expostos | CRITICAL | um vazamento vira acesso às contas |
| AP06 | Regra ou SQL no lugar errado | HIGH | a regra só se testa por HTTP e acaba copiada |
| AP07 | Acoplamento forte, sem injeção de dependência | HIGH | não se testa sem banco ou serviço real |
| AP08 | Estado global mutável | HIGH | uma requisição interfere na outra |
| AP09 | Operação de vários passos sem transação | HIGH | uma falha no meio deixa dados pela metade |
| AP10 | Configuração insegura por padrão | HIGH | a aplicação nasce vulnerável quando ninguém configura nada |
| AP11 | Consultas N+1 | MEDIUM | o número de consultas cresce com os dados |
| AP12 | Validação ausente ou inconsistente | MEDIUM | dado inválido entra no banco ou vira erro 500 |
| AP13 | Código ou regra duplicada | MEDIUM | a correção de uma cópia não chega às outras |
| AP14 | Middleware e tratamento de erros inadequados | MEDIUM | falhas somem ou revelam detalhes internos |
| AP15 | APIs obsoletas e dependências desatualizadas | MEDIUM | a próxima atualização quebra a aplicação (exigido pelo enunciado) |
| AP16 | Nomes que não comunicam | LOW | cada leitor precisa redescobrir o significado |
| AP17 | Números e textos mágicos | LOW | não se sabe de onde o valor veio nem onde mais aparece |
| AP18 | Código morto | LOW | o leitor supõe que funciona e gasta tempo mantendo |

Os Bugs Funcionais têm seção própria no catálogo. Detectá-los exige refazer as contas da regra, e não reconhecer um padrão de código.

## Independência de tecnologia

- Os anti-patterns e os sinais são descritos por conceito, e a tabela de APIs obsoletas é separada por stack.
- A análise usa dois sinais, manifesto e imports, e tem um caminho para stacks fora da tabela: manifesto, criação do servidor e declaração de rotas.
- A arquitetura alvo respeita a convenção do framework e evolui a estrutura que o projeto já tem.
- Os exemplos do playbook usam um domínio neutro, reservas de hotel, para não ensinar a skill a reconhecer os projetos do desafio.
- O comparador usa apenas HTTP e a biblioteca padrão do Python.
- Além dos três projetos, houve execuções em um projeto de controle em PHP, um em C# e em sistemas reais ([testes adicionais](resultados.md#testes-adicionais)).

## Desafios e soluções

| Desafio | Como foi resolvido |
|---|---|
| Em um teste, o resumo da Fase 1 não chegou ao usuário | resumo, relatório e pergunta passaram a sair em uma única resposta |
| A skill criou um script antes do "y" e relatou errado o que executou | proibido criar arquivo ou executar código antes do "y", e exigido o relato exato |
| Correções quebravam o contrato, como recusar requisição que funcionava | regra nova vira sugestão; diferença permitida precisa de motivo |
| Achado dado como corrigido ainda aceitava dado inválido | definição de dado inválido e teste da entrada do relatório na versão final (o problema [voltou em parte](resultados.md#anti-patterns-restantes)) |
| Projeto com login e sem papéis ficou sem nível Administrador | nesse caso, Produção aceita apenas o `ADMIN_TOKEN` nessas rotas |
| "0 restantes" escondia o que vale apenas em Produção | linhas próprias na saída para isso e para as exceções aceitas |
| Achados com consequência exagerada ou sem confirmação | a skill tenta derrubar cada achado antes de registrar; sem confirmação, não registra |
| Sistema grande não cabe em uma leitura | escopo por funcionalidade e cobertura declarada |
| Rota de SQL devolvia senhas por junções com `USING` e `NATURAL` | a consulta passou a rodar sobre dados sem as senhas (0.6.8), e o projeto 1 foi refeito |

A lista completa está no [diário](../diario-da-skill.md#dificuldades-e-soluções).

## Iterações

Foram 18 versões, da 0.1.0 à 0.6.8.

| Versão | O que mudou |
|---|---|
| 0.1.0 | primeiro rascunho das Fases 1 e 2 |
| 0.2.0 | resposta única, leitura sem execução, agrupamento por severidade e mais perguntas sobre Bugs Funcionais |
| 0.3.0 | integração simulada deixou de ser achado próprio |
| 0.4.0 | Fase 3 completa; relatório legível em Markdown e segredos curtos mascarados |
| 0.5.0 | restrição nova passou a contar como quebra de contrato; recomendações limitadas ao que a Fase 3 faz |
| 0.5.1 | rota esquecida aberta entrou nas diferenças permitidas; chave sem uso é apagada |
| 0.5.2 | definição de dado inválido, login sem papéis, falhas internas na comparação e `http_contract.py` |
| 0.5.3 | suposição não declarada pelo projeto deixou de ser achado |
| 0.5.4 | quatro casos de borda do `http_contract.py` |
| 0.6.0 | escopo opcional por funcionalidade |
| 0.6.1 | contagem apenas do que foi lido, citações reabertas e critérios de severidade |
| 0.6.2 | achado que depende de algo não confirmado não é registrado |
| 0.6.3 | consulta externa sem dados do projeto |
| 0.6.4 | limite que o projeto não define deixou de ser achado |
| 0.6.5 | revisão do rascunho para retirar achado com impacto não confirmado |
| 0.6.6 | `SKILL.md` alinhado ao catálogo sobre dúvidas |
| 0.6.7 | pasta temporária única; API obsoleta só com confirmação; `ADMIN_TOKEN` abre as Rotas Sensíveis |
| 0.6.8 | rotas que executam SQL consultam dados sem senhas |

Os testes e os números de cada versão estão no [diário](../diario-da-skill.md#iterações).
