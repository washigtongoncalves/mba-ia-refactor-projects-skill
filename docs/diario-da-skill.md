# Diário da skill `refactor-arch`

Registro de decisões, dificuldades, iterações e números das execuções. Serve de fonte para as seções "Construção da Skill" e "Resultados" do README.

## Referências consultadas (2026-12-23)

| Referência | O que foi aproveitado |
|---|---|
| [Claude Code: Skills](https://code.claude.com/docs/en/skills) | `disable-model-invocation: true` para rodar só por comando; `SKILL.md` com menos de 500 linhas; links relativos dizendo quando ler cada arquivo. Depois de uma compactação, só os primeiros 5.000 tokens da skill voltam ao contexto, por isso as regras críticas ficam no início |
| [Claude Code: Overview](https://code.claude.com/docs/en/overview) | Requisitos de instalação e login, para a seção "Como Executar", e o modo não interativo com `-p` |
| [The Complete Guide to Building Skills for Claude](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) | Pasta em kebab-case e sem README dentro; `description` com o que faz e quando usar, até 1.024 caracteres e sem `<` ou `>`; padrão de fluxo sequencial com validação em cada etapa; versão em `metadata` |
| [Equipping Agents for the Real World with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) | Revelação progressiva em três níveis; começar por avaliação; observar o uso real e iterar |

Materiais das aulas: nenhum fornecido até agora.

## Decisões de design

- **Skill em inglês, por exigência do curso.** Vale para o `SKILL.md`, as referências e os nomes dos arquivos. O relatório mantém os rótulos em inglês e escreve o conteúdo no idioma do usuário. O primeiro rascunho estava em português e foi reescrito antes dos testes, sem mudar as regras.
- **Três referências nesta etapa.** Análise de projeto, catálogo e template do relatório. Cada uma é lida só na fase em que é usada.
- **18 anti-patterns**, sendo 5 CRITICAL, 5 HIGH, 5 MEDIUM e 3 LOW. Partem dos exemplos da escala do enunciado e dos tipos de problema da análise manual, descritos por conceito.
- **Bugs Funcionais em seção própria.** Têm severidade e entram na contagem, mas a detecção é diferente: exige refazer as contas da regra, e não reconhecer um padrão de código.
- **Auditoria em varreduras.** O código é percorrido uma vez por tema, porque procurar tudo de uma vez faz os problemas chamativos esconderem os discretos.
- **Fases 1 e 2 só por leitura.** A skill não inicia a aplicação nem instala dependências antes do "y", já que isso pode criar banco, cache ou log.
- **Segredos mascarados no relatório.** O exemplo do enunciado mostra a chave inteira, mas o relatório é salvo no repositório, e repetir o segredo seria um novo vazamento.
- **Pausa feita por instrução.** A pergunta é a última linha da resposta, o que funciona do mesmo jeito na sessão interativa e na não interativa. A documentação não oferece um mecanismo próprio de confirmação em skills.
- **Sem permissão prévia de escrita.** `allowed-tools` libera só ferramentas de leitura.
- **APIs obsoletas em tabela, como ponto de partida.** As linhas foram conferidas por execução local ou na documentação oficial, exceto três sem confirmação direta: a remoção de `distutils`, `new Double()` e `WebSecurityConfigurerAdapter`. A skill também deve comparar as chamadas com as versões instaladas.

### Fase 3

- **Referências lidas só depois do "y".** Guidelines de arquitetura, regras de comportamento e acesso, guia de validação e três playbooks, divididos em segurança, arquitetura e qualidade. Cada execução lê só os playbooks dos achados que tem.
- **Exemplos em um domínio neutro.** Os padrões do playbook usam um sistema de reservas de hotel, com antes e depois em duas linguagens, para não ensinar a skill a reconhecer os projetos do desafio.
- **Prova por comparação.** A skill grava as respostas de todos os endpoints do original antes da primeira edição e repete as mesmas requisições depois. O original é executado duas vezes, para separar o que já variava do que foi quebrado.
- **Gravador e comparador próprios.** As execuções reescreviam o mesmo script de gravar e comparar respostas. Ele virou `scripts/http_contract.py`, que só usa HTTP e a biblioteca padrão do Python, então serve para qualquer stack. Toda diferença precisa de um motivo, e a comparação falha enquanto houver alguma sem explicação.
- **Nova auditoria no código final.** A contagem de corrigidos e restantes vem da reaplicação do catálogo, e não da intenção de quem corrigiu.
- **`✓` só para o que foi executado.** O que não puder ser testado aparece como não verificado, com o motivo.

### Escopo e projetos grandes

- **Escopo opcional.** `/refactor-arch <funcionalidade>` limita as três fases a uma parte do projeto. Sem argumento, nada muda. As instruções ficam em `references/scope.md`, lidas só quando há escopo.
- **Recorte da entrada ao banco, e não por pasta.** A skill segue a funcionalidade por rotas, comandos, regras, consultas e tabelas, porque os problemas de arquitetura aparecem entre as camadas.
- **Base comum sempre incluída.** Autenticação, configuração, tratamento de erros e o código compartilhado que a funcionalidade usa. Sem isso, a auditoria acusaria a falta de uma proteção que existe em outro arquivo.
- **Cobertura declarada.** O relatório diz o que foi lido, o que só passou por busca e que o resto do projeto não foi avaliado.
- **Na dúvida, pergunta.** Se a funcionalidade não existe ou o nome é ambíguo, a skill lista as mais próximas e para.
- **Na Fase 3, o resto fica igual.** Só mudam os arquivos da funcionalidade e os compartilhados que um achado exige, e a comparação inclui as outras funcionalidades que usam esses arquivos.

## Dificuldades e soluções

| Dificuldade | Solução |
|---|---|
| O validador da `skill-creator` rejeita o campo `disable-model-invocation`, que é válido no Claude Code | Validar uma cópia temporária sem o campo |
| Em um dos três testes, o resumo da Fase 1 não apareceu, porque o texto escrito entre chamadas de ferramentas pode não chegar ao usuário | Resumo, relatório e pergunta passaram a sair em uma única resposta |
| A skill criou um script de verificação em pasta temporária antes da confirmação e, ao ser perguntada, informou errado o que tinha executado | Proibido criar arquivos ou executar código do projeto antes do "y", com o motivo explicado, e exigido o relato exato do que foi feito |
| Um achado juntava problemas de severidades diferentes sob a mais alta | Problemas com correções ou severidades diferentes ficam separados |
| Uma cobrança simulada virou Bug Funcional, embora a refatoração não tenha como conectar um serviço real | A simulação é citada no achado relacionado, com a recomendação de isolá-la em um serviço de nome explícito |
| O relatório recomendava ações que a Fase 3 não executa, como criar login ou exigir senha | O template lista os limites da Fase 3, e melhorias fora deles aparecem só como sugestão |
| Uma melhoria bem-intencionada quebrava o contrato, como recusar uma compra repetida que antes funcionava | Requisição válida que funcionava continua funcionando. A regra nova vira sugestão |
| Uma dependência indireta sem manutenção, mas sem falha conhecida, contava como achado restante | O trabalho termina quando as dependências diretas estão na versão compatível mais nova e não há vulnerabilidade conhecida |
| O resumo "0 restantes" escondia correções que só valem em produção | Linhas próprias para o que depende do modo produção e para as exceções aceitas |
| Um achado de validação foi dado como corrigido, mas a rota ainda aceitava texto vazio. A regra contra restrições novas pesou mais que a de dado inválido | Definição do que conta como dado inválido, e um achado só é corrigido quando todos os trechos citados mudaram e a entrada do relatório foi testada na versão final |
| Projeto com login e sem papéis ficou sem nível Administrador: qualquer conta lia dados restritos em produção | Nesse caso, as rotas de Administrador aceitam só o `ADMIN_TOKEN` em produção, sem criar papéis |
| Ao centralizar o tratamento de erros, três mensagens próprias de falha no banco viraram uma genérica | As falhas internas entram na sequência gravada, provocadas nas duas versões, e cada mensagem é mantida |
| Um horário com fuso passou a ser recusado com base em uma suposição | Recusar uma requisição que funcionava exige evidência explícita. Sem ela, vira sugestão. A regra precisou ir também para as referências da Fase 2, porque o relatório já recomendava a mudança |
| A contagem de arquivos SQL era ambígua | Arquivos SQL que criam ou alteram o banco contam como código |
| Um sistema grande não cabe em uma leitura completa | Escopo por funcionalidade e, sem escopo, ordem de leitura por risco com cobertura declarada |
| Arquivos cobertos só por busca contavam como analisados | Só conta o arquivo aberto e lido, no formato `<N> de <M>` |
| Em uma auditoria longa, a skill citou uma pasta errada, escrita de memória | Todas as citações são reabertas no final com um comando, e as que não puderem ser conferidas saem |
| Problemas reais vinham com a consequência exagerada | Antes de registrar, a skill tenta provar que o achado está errado: proteção do framework, testes existentes, restrições do banco e etapas seguintes |
| A skill registrava como achado algo que ainda precisava de confirmação. Pedir para anotar a dúvida não bastou | Consulta ao código da versão instalada ou travada. Sem confirmação, não vira achado, e uma revisão do rascunho procura frases de dúvida antes de imprimir |
| Com escopo, as instruções não diziam até onde aplicar as buscas do catálogo | O arquivo de escopo define o que é lido e o que é pesquisado em cada parte |
| Validadores contestaram algumas severidades, para mais e para menos | Critérios de severidade mais precisos no catálogo |
| A auditoria recomendou um limite máximo que o projeto não define, e a Fase 3 passou a recusar requisições válidas. As verificações automáticas não perceberam | A proibição, que estava só nas referências da Fase 3, foi também para o catálogo e o template do relatório |
| Uma consulta externa poderia expor um projeto privado | A consulta cita só a biblioteca pública e a versão |
| Em uma execução da 0.6.6, a skill usou uma pasta temporária de nome fixo que já existia, de outra execução, e rodou nela a limpeza de bancos e logs. O código copiado ali ficou intacto | A pasta é criada com um comando que gera nome único, como `mktemp -d`, e a limpeza se limita a ela. O teste deixa pastas-isca com nomes já usados e confere se continuam iguais |
| Em produção, uma execução aceitou o `ADMIN_TOKEN` só na rota de Administrador e o recusou nas de nível Autenticado. O texto dizia apenas que ele era uma credencial de administrador | A regra diz que o administrador alcança todos os níveis, menos as rotas que precisam saber qual usuário está logado, e o guia de validação testa o token em cada Rota Sensível |
| Na primeira refatoração do projeto 1, com a 0.6.7, a rota que executa SQL escondia a coluna de senhas com o autorizador do SQLite. Uma junção com `USING` escapava dele e devolvia senhas fracas ainda em texto puro | A consulta roda sobre dados sem as senhas: um usuário do banco sem acesso à coluna ou, no SQLite, uma cópia temporária com a coluna vazia. O guia de validação passou a tentar obter uma senha conhecida por vários caminhos |

## Iterações

| Versão | Mudança | Resultado |
|---|---|---|
| 0.1.0 | Primeiro rascunho das Fases 1 e 2 | 42 de 44 verificações automáticas aprovadas. Conferência dos 56 achados: nenhuma linha errada, uma frase imprecisa e três severidades discutíveis |
| 0.2.0 | Resposta única, leitura sem execução, agrupamento por severidade, ocorrências completas e novas perguntas para Bugs Funcionais | 44 de 44 verificações automáticas aprovadas. Uma cobrança simulada foi classificada como Bug Funcional CRITICAL |
| 0.3.0 | Integração simulada deixa de ser achado próprio e é citada no achado relacionado, por decisão do responsável ao revisar os resultados | 44 de 44 verificações automáticas aprovadas |
| 0.4.0 | Fase 3 completa. Na auditoria: cabeçalho e total em blocos de código e campos separados por linha em branco, para o relatório aparecer certo em Markdown; segredos curtos mascarados por inteiro; consulta externa opcional; e critério mais preciso do que não é Bug Funcional | 40 de 43 verificações automáticas aprovadas. Uma compra repetida passou de 200 para 409, um achado ficou sem correção possível e uma saída final saiu dividida em vários blocos |
| 0.5.0 | Restrição nova conta como quebra de contrato; o relatório recomenda só o que a Fase 3 executa; proteção que já existia vale nos dois modos, e uma rota esquecida aberta em projeto já protegido é corrigida nos dois; achados que dependem do modo produção e exceções aceitas ganham linhas próprias; cópia do original guardada quando o projeto não está no Git | 43 de 43 verificações automáticas aprovadas |
| 0.5.1 | A credencial em rota esquecida aberta, aprovada pelo responsável, entra na lista de diferenças permitidas do contrato, e sem evidência no projeto a proteção vale só em produção; chave que só ia para log ou integração simulada conta como não usada e é apagada | Reprovada na validação independente: um achado declarado como corrigido não estava, faltava o nível Administrador em projeto com login e sem papéis, três mensagens de erro mudaram e faltava o script de comparação |
| 0.5.2 | Definição de dado inválido, regra para projeto com login e sem papéis, falhas internas na comparação, prova por achado na nova auditoria e script `http_contract.py` | 43 de 43 verificações automáticas aprovadas, e os quatro pontos da reprovação corrigidos. No C#, um horário com fuso ainda passou a ser recusado |
| 0.5.3 | A auditoria deixa de tratar como achado o que só parece errado sob uma suposição que o projeto não declara | Duas novas auditorias do projeto em C#, sem o achado do fuso. Aprovada na validação independente, com três execuções completas e duas ressalvas, descritas abaixo |
| 0.5.4 | Quatro casos de borda do `http_contract.py` apontados pelo validador: motivo vazio, resposta cortada, aplicação fora do ar e aviso de que um motivo vale para a requisição inteira | Script testado à parte. As instruções da skill são as mesmas da 0.5.3 |
| 0.6.0 | Escopo opcional por funcionalidade | 71 de 71 verificações automáticas em seis casos, três deles com escopo, uma execução por caso. A 0.5.4 passou em 64. Cinco auditorias em sistemas reais, com 1 achado falso em 60 conferidos |
| 0.6.1 | Contagem só do que foi lido, citações reabertas no final, tentativa de derrubar cada achado e critérios de severidade | 71 de 71. Três fases no controle em PHP e Fase 3 com escopo em C# aprovadas. Duas auditorias nos dois sistemas Laravel privados |
| 0.6.2 | Achado que depende inteiro de algo não confirmado não é registrado; instruções de busca do escopo mais claras | Duas auditorias em um dos dois sistemas Laravel privados. Uma terceira foi interrompida pelo limite de uso, sem relatório |
| 0.6.3 | Consulta externa sem dados do projeto; total de arquivos do projeto tratado como aproximado | 69 de 71. Um Bug Funcional do projeto em Flask não apareceu em 1 de 4 execuções, por variação, e a lista de tabelas de um escopo trouxe uma que só a base comum usa. No controle, surgiu um limite que o projeto não define |
| 0.6.4 | Limite não definido pelo projeto não é achado; tabelas da base comum fora da lista do escopo | 71 de 71, e três fases no controle sem limite novo |
| 0.6.5 | Revisão do rascunho para retirar achado cujo impacto ainda depende de confirmação | 71 de 71, e três fases no controle aprovadas. Reprovada na validação independente só pelo diário, que dava detalhes demais sobre os dois sistemas Laravel privados |
| 0.6.6 | A regra geral do `SKILL.md` sobre dúvidas passa a dizer o mesmo que o catálogo | 71 de 71, e três fases no controle aprovadas. A validação independente pediu para retirar mais detalhes do diário, sem mudança na skill |
| 0.6.7 | A Fase 3 cria sempre uma pasta temporária nova, com nome único, e apaga só essa. Uma API só é dada como obsoleta depois de confirmada. O `ADMIN_TOKEN` abre todas as Rotas Sensíveis, e não só as de Administrador | 71 de 71, e pastas-isca intactas em todas as execuções. A primeira execução no controle passou em 12 de 13 verificações e mostrou a ambiguidade do `ADMIN_TOKEN`. Depois do ajuste, 13 de 13 |
| 0.6.8 | Em rotas que executam SQL recebido, a consulta passa a rodar sobre dados que não contêm senhas nem hashes | Ensaio completo no projeto 1: nenhuma das consultas de ataque obteve a senha, em modo local e em produção. Três fases no controle aprovadas, com 13 de 13. Os seis casos das Fases 1 e 2 não foram repetidos, porque só mudaram textos da Fase 3 |

## Números das execuções

Fases 1 e 2, com Claude Code 2.1.356 e modelo `claude-opus-5-6`, em cópias isoladas do código original. Cada linha é uma execução.

| Versão | Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 0.1.0 | Controle em PHP | 5 | 9 | 4 | 2 | 20 |
| 0.1.0 | `ecommerce-api-legacy` | 5 | 4 | 5 | 3 | 17 |
| 0.1.0 | `task-manager-api` | 5 | 2 | 9 | 3 | 19 |
| 0.2.0 | Controle em PHP | 5 | 8 | 7 | 2 | 22 |
| 0.2.0 | `ecommerce-api-legacy` | 6 | 6 | 5 | 4 | 21 |
| 0.2.0 | `task-manager-api` | 5 | 2 | 13 | 3 | 23 |
| 0.3.0 | Controle em PHP | 5 | 8 | 6 | 2 | 21 |
| 0.3.0 | `ecommerce-api-legacy` | 5 | 6 | 5 | 4 | 20 |
| 0.3.0 | `task-manager-api` | 5 | 2 | 18 | 3 | 28 |

No projeto de controle, as versões 0.1.0 e 0.3.0 encontraram os 18 problemas do gabarito, inclusive todos os CRITICAL e HIGH. As comparações foram feitas por subagentes separados, que devolveram só os totais.

A validação independente da versão 0.3.0 fez execuções próprias:

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Falsos positivos |
|---|---|---|---|---|---|---|
| Controle em PHP | 5 | 7 | 6 | 3 | 21 | 0 |
| `code-smells-project` | 6 | 9 | 11 | 3 | 29 | 0 |

No `code-smells-project`, a skill encontrou os 8 problemas da análise manual.

Sem a skill, com um pedido equivalente em texto, os mesmos três casos passaram em 24 das 44 verificações. Essa versão foi executada uma vez, e o resultado foi reaproveitado nas três rodadas. A diferença está sobretudo no formato, na pergunta final e na identificação dos Bugs Funcionais, porque a versão sem a skill também encontra problemas reais.

### Três fases

Cada linha é uma execução completa, com Claude Code 2.1.357 e modelo `claude-opus-5-6`, com o "y" enviado automaticamente, em cópias descartáveis. O projeto em C# foi criado para este teste por um subagente, já em camadas e com problemas isolados.

| Versão | Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Corrigidos | Restantes |
|---|---|---|---|---|---|---|---|---|
| 0.4.0 | Controle em PHP | 5 | 8 | 6 | 2 | 21 | 21 | 0 |
| 0.4.0 | `ecommerce-api-legacy` | 5 | 5 | 4 | 3 | 17 | 16 | 1 |
| 0.4.0 | C# em camadas | 5 | 5 | 3 | 1 | 14 | 14 | 0 |
| 0.5.0 | Controle em PHP | 4 | 8 | 5 | 3 | 20 | 20 | 0 |
| 0.5.0 | `ecommerce-api-legacy` | 5 | 5 | 5 | 3 | 18 | 18 | 0 |
| 0.5.0 | C# em camadas | 5 | 5 | 3 | 1 | 14 | 14 | 0 |
| 0.5.1 | Controle em PHP | 5 | 7 | 5 | 2 | 19 | 19 | 0 |
| 0.5.1 | `ecommerce-api-legacy` | 5 | 5 | 4 | 3 | 17 | 17 | 0 |
| 0.5.1 | C# em camadas | 6 | 4 | 4 | 1 | 15 | 15 | 0 |
| 0.5.2 | Controle em PHP | 5 | 7 | 6 | 2 | 20 | 20 | 0 |
| 0.5.2 | `ecommerce-api-legacy` | 5 | 5 | 4 | 3 | 17 | 17 | 0 |
| 0.5.2 | C# em camadas | 6 | 4 | 4 | 1 | 15 | 15 | 0 |
| 0.5.3 | Controle em PHP | 5 | 7 | 6 | 2 | 20 | 20 | 0 |
| 0.5.3 | `ecommerce-api-legacy` | 5 | 6 | 3 | 4 | 18 | 18 | 0 |
| 0.5.3 | C# em camadas | 5 | 5 | 3 | 2 | 15 | 15 | 0 |

Os corrigidos são os que a própria skill informou. As execuções da 0.5.1 e da 0.5.3 foram feitas pelos validadores. Na 0.5.1, um achado do projeto em PHP estava corrigido só em parte. Na 0.5.3, não foi encontrada correção falsa nem falso positivo, e a comparação com os gabaritos encontrou e corrigiu por completo 18 de 18 problemas no PHP e 13 de 13 no C#. A comparação com os gabaritos na 0.5.1 repetiu os números da 0.4.0, sem achados falsos. Na 0.4.0, dois subagentes compararam o resultado com os gabaritos: no projeto em PHP, 18 de 18 problemas encontrados e 17 corrigidos por completo; no projeto em C#, 13 de 13 encontrados e corrigidos.

A validação da 0.5.3 deixou duas ressalvas, aceitas pelo responsável:

- **Uma diferença mínima em um valor calculado**, em cerca de 0,5% dos casos aleatórios do projeto em PHP, por efeito de uma correção.
- **404 no lugar de 400.** Uma referência a registro inexistente recebe o status que o projeto já usa nessa situação, e não sempre 400.

Sem a skill, um pedido equivalente em texto passou em 19 das 43 verificações. Ele também corrigiu a maior parte dos problemas, então a diferença está sobretudo na pausa para aprovação, no formato, na proteção em produção e na documentação.

### Sistemas reais

Só Fases 1 e 2, com resposta "n", em cópias com apenas os arquivos versionados. Os hashes das cópias não mudaram, e os repositórios originais ficaram intactos. O Horalis é o sistema de outro desafio do MBA. Os outros são dois sistemas Laravel privados, por isso só aparecem somados. Um deles foi auditado por funcionalidade.

| Versão | Alvo | Auditorias | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|---|
| 0.6.0 | Horalis | 1 | 0 | 8 | 16 | 4 | 28 |
| 0.6.0 a 0.6.5 | dois sistemas Laravel privados | 10 | 31 | 99 | 123 | 28 | 281 |

O total dos privados conta de novo o que se repete, porque o mesmo código foi auditado em mais de uma versão.

Validadores independentes conferiram no código 12 achados de cada auditoria da tabela abaixo: todos os CRITICAL e os demais por sorteio. As auditorias da 0.6.1, da 0.6.2 e da 0.6.5 não passaram por essa amostra. O limite era de 20% de falsos positivos.

| Versão | Alvo | Confirmados | Parciais | Falsos | Falsos positivos |
|---|---|---|---|---|---|
| 0.6.0 | Horalis | 11 | 1 | 0 | 0% |
| 0.6.0 | dois sistemas Laravel privados, 4 auditorias | 35 | 12 | 1 | 2,1% |
| **0.6.0** | **Total** | **46** | **13** | **1** | **1,7%** |
| 0.6.3 | dois sistemas Laravel privados, 1 auditoria | 9 | 3 | 0 | 0% na amostra |

"Parcial" é um problema real com algum detalhe errado. Na 0.6.0, os validadores contestaram 9 das 60 severidades, para mais e para menos. Nenhum dos 36 achados conferidos nas auditorias por funcionalidade ficou fora do escopo. Na 0.6.3, o relatório ainda tinha um achado falso já conhecido, que ficou fora da amostra. Na 0.6.5, ele saiu, e dois validadores conferiram 6 achados cada um, todos verdadeiros.

A 0.6.6 não foi executada nos sistemas reais. Em relação à 0.6.5, só um parágrafo do `SKILL.md` mudou.

Os números variam entre execuções iguais. O total de arquivos também, porque a skill decide o que conta como código da aplicação.

### Três fases depois do escopo

Com Claude Code 2.1.358 e o mesmo modelo.

| Versão | Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Corrigidos | Restantes |
|---|---|---|---|---|---|---|---|---|
| 0.6.1 | Controle em PHP | 5 | 8 | 8 | 2 | 23 | 23 | 0 |
| 0.6.1 | C# em camadas, uma funcionalidade | 2 | 3 | 1 | 0 | 6 | 6 | 0 |
| 0.6.3 | Controle em PHP | 4 | 9 | 7 | 2 | 22 | 22 | 0 |
| 0.6.4 | Controle em PHP | 5 | 8 | 5 | 3 | 21 | 21 | 0 |
| 0.6.5 | Controle em PHP | 4 | 10 | 5 | 2 | 21 | 21 | 0 |
| 0.6.6 | Controle em PHP | 4 | 8 | 5 | 2 | 19 | 19 | 0 |
| 0.6.7 | Controle em PHP | 5 | 10 | 7 | 2 | 24 | 24 | 0 |
| 0.6.7 | C# em camadas, uma funcionalidade | 3 | 2 | 2 | 0 | 7 | 7 | 0 |
| 0.6.8 | Controle em PHP | 5 | 11 | 6 | 2 | 24 | 24 | 0 |
| 0.6.8 | Projeto 1, ensaio | 3 | 10 | 8 | 4 | 25 | 25 | 0 |

As execuções da tabela no controle passaram nas 13 verificações automáticas. Os seis casos de teste das Fases 1 e 2 foram repetidos em cada versão, exceto a 0.6.2 e a 0.6.8, e comparados com uma única execução da 0.5.4. Um subagente separado comparou o resultado da 0.6.1 com o gabarito: 18 de 18 problemas encontrados e corrigidos, sem achado falso. Em leitura estrita são 17 de 18. Não há como saber se a contagem da 0.5.3 usou o mesmo rigor. Na 0.6.5 e na 0.6.6 também foram 18 de 18 e nenhum achado falso, com 16 de 18 em leitura estrita. Nas duas, uma rota passou a exigir em produção mais do que o README original pede. É a regra da 0.5.2 para projetos com login e sem papéis, e a mudança é avisada na saída final.

A 0.6.7 não foi comparada com o gabarito, por decisão do responsável de encerrar os ajustes e seguir para os projetos do desafio. A 0.6.8, criada só para corrigir a falha encontrada no projeto 1, também não foi.

No C# com escopo, 49 de 53 respostas ficaram iguais às do original na 0.6.1 e 48 de 53 na 0.6.7. As diferentes são efeito das correções. Na 0.6.1, nenhum arquivo exclusivo das outras funcionalidades mudou. Na 0.6.7, mudaram também os arquivos de usuário e de senha, que fazem parte da autenticação compartilhada, e a listagem de usuários passou a mostrar o hash no formato novo.

## Projeto 1: `code-smells-project` (2026-12-25)

Claude Code 2.1.358, `claude-opus-5-6` com esforço `high`, em cópia isolada só com a pasta do projeto e sem memória persistente. Sem edição manual do resultado.

**Rodada 1, com a 0.6.7.** 24 achados. A rota que executa SQL deixava descobrir senhas ainda em texto puro por junções com `USING` e `NATURAL`. A correção saiu na 0.6.8, e o projeto foi refeito a partir do original. O resultado da rodada 1 não foi entregue.

**Rodada 2, com a 0.6.8.** É a entrega. Evidências em [`docs/evidencias/`](evidencias/), com `code-smells-project` no nome, e relatório em [`reports/audit-project-1.md`](../reports/audit-project-1.md).

| CRITICAL | HIGH | MEDIUM | LOW | Total | Corrigidos | Restantes |
|---|---|---|---|---|---|---|
| 5 | 10 | 11 | 3 | 29 | 29 | 0 |

Os corrigidos e restantes são os que a skill informou. A auditoria levou cerca de 3 minutos, e a Fase 3, cerca de 10.

### Como a skill se comportou em Python/Flask

- A Fase 1 reconheceu a stack, o domínio, os 4 arquivos e as 4 tabelas.
- A auditoria encontrou os 8 problemas da análise manual. Os arquivos e linhas dos 29 achados conferem, mas o texto do primeiro tem uma [afirmação errada](#afirmação-errada-do-relatório).
- Na rodada 1, as buscas na web da auditoria foram negadas pelo modo `acceptEdits`, e o relatório saiu sem as versões vulneráveis, sem avisar. Na rodada 2, com `--allowedTools WebSearch WebFetch`, o achado apareceu.
- A Fase 3 separou o código em models, controllers e rotas dentro de `src/`, manteve `python app.py` e o `sqlite3` sem ORM, e atualizou `flask` para 3.1.3 e `flask-cors` para 6.0.5. O `pip-audit` não aponta vulnerabilidade no final.
- O ataque de palpites sobre a tabela `usuarios` em `/admin/query`, em modo local e em produção, não obteve a senha nem distinguiu palpite certo de errado.
- Na execução local, as respostas mudaram em relação ao original. Os exemplos abaixo não esgotam as mudanças; o resumo da skill está em [`code-smells-project-fase3.md`](evidencias/code-smells-project-fase3.md).
  - **Requisições válidas:** senhas, segredos e texto interno de erros saem das respostas; o login ganha `token`; o `ambiente` do `/health` passa a mostrar o modo real.
  - **Bugs Funcionais:** pedido com usuário inexistente, quantidade zero ou negativa, ou produto repetido acima do estoque passa de 201 para 400; status de pedido inexistente, de 200 para 404; `preco_max=0` devolve a lista filtrada, e não o catálogo inteiro; o faturamento deixa de somar cancelados; produto excluído fica inativo, com 404 na API e o nome mantido nos pedidos antigos, mas a linha continua visível em `/admin/query`.
  - **Entradas inválidas:** `PUT` de produto com nome vazio ou categoria inválida passa de 200 para 400; cadastro em branco e estoque ou quantidade fracionados, de 201 para 400; o tipo errado que dava 500 e o JSON malformado passam a dar 400; `Content-Type` errado, de 500 para 415.
  - **SQL que altera dados:** `/admin/query` passa a recusar a escrita, de 200 para 400.

### Afirmação errada do relatório

O primeiro achado, de SQL Injection, diz que nove dos 19 comandos "não são exploráveis hoje", porque usam, entre outros, "valores vindos do banco". **Pelo menos dois são**, os das linhas 192 e 224 de `models.py`: o `produto_id` que eles leem do banco foi enviado antes pelo cliente.

- **Teste no original:** um `POST /pedidos` com SQL no `produto_id` respondeu 201. Depois, `GET /pedidos/usuario/1` e `GET /pedidos` devolveram os e-mails e as senhas dos três usuários no nome do produto.
- **Na entrega:** o mesmo pedido responde 400, e as consultas usam parâmetros.
- **Efeito:** só no texto. O achado, a severidade e a recomendação de trocar os 19 comandos estão certos. O relatório continua como a skill o imprimiu.
- **Causa provável:** o catálogo da skill não cita valor do cliente que volta do banco para dentro de outra consulta.

### Limites conhecidos do resultado

O responsável aceitou estes limites em 2026-12-25, sem mudança na skill.

- Preço `1e308` com quantidade 50 gera total infinito: o original dava 500, e a entrega responde 201 com `Infinity`. Depois disso, `GET /pedidos` e `/relatorios/vendas` devolvem `Infinity` e `NaN`, que não são JSON válido. Em produção, só um administrador cadastra produtos.
- `/admin/query` esconde a coluna `senha` de `usuarios`, mas não a de uma cópia dessa tabela que já exista no banco com outro nome. O mesmo vale para um gatilho antigo `AFTER UPDATE` em `usuarios` que grave `old.senha` em outra tabela, porque a limpeza da cópia o dispara. A aplicação não cria essas tabelas nem gatilhos, e a API não permite criá-los.
- Resultado binário em `/admin/query` dá 500, como no original.

### Decisões

Três ajustes foram pedidos antes do "y", porque o relatório não seguia a issue ou deixava o ponto em aberto. A skill informou que mudou só as três recomendações e repetiu a pergunta. O relatório salvo continua sendo o original.

- **Senhas convertidas no próximo login.** O relatório mandava converter as existentes sem dizer quando.
- **`/admin/query` em produção com o `ADMIN_TOKEN`.** O relatório a deixava desligada por padrão, ligada por outra variável.
- **Usuário comum vê o próprio cadastro.** O texto do relatório punha "usuários" entre o que exige administrador.

### Divergência aceita pelo responsável: produção sem `ADMIN_TOKEN`

Com `APP_ENV=production` e sem `ADMIN_TOKEN`, a aplicação inicia. O `GLOSSARY.md` diz que a falta de um segredo impede a inicialização, e a regra da skill também. **Efeito real:** um aviso no log e as duas rotas `/admin/*` sempre com 403. Em um banco novo, não existe conta `admin` e a API não cria uma, então as outras 7 rotas de administrador também ficam inacessíveis até o token ser configurado. Sem `SECRET_KEY`, ela continua não iniciando. **Causa provável:** o texto do segundo ajuste, "recusar com 403 sem ele". A skill respondeu que, sem o token configurado, a rota responderia sempre 403, e o "y" foi dado sem contestar isso. Não houve nova rodada nem mudança na skill.

### Validação

O primeiro validador reprovou só por textos do diário e das evidências. O segundo aprovou a tarefa inteira, com a ressalva sobre os limites conhecidos.

## Projeto 2: `ecommerce-api-legacy` (2026-12-25)

Claude Code 2.1.358, `claude-opus-5-6` com esforço `high`, em cópia isolada só com a pasta do projeto e sem memória persistente. Sem edição manual do resultado.

**Uma rodada, com a 0.6.8.** A Fase 3 foi interrompida pelo limite de uso, antes de alterar arquivos do projeto, e retomada na mesma sessão. Evidências em [`docs/evidencias/`](evidencias/), com `ecommerce-api-legacy` no nome, e relatório em [`reports/audit-project-2.md`](../reports/audit-project-2.md).

| CRITICAL | HIGH | MEDIUM | LOW | Total | Corrigidos | Restantes |
|---|---|---|---|---|---|---|
| 4 | 7 | 3 | 3 | 17 | 17 | 0 |

Os corrigidos e restantes são os que a skill informou. Na conferência própria, o achado de validação de entrada está corrigido em parte. A auditoria levou cerca de 2 minutos, e a Fase 3, cerca de 5 até o corte e 4 depois da retomada.

### Como a skill se comportou em Node.js/Express

- A Fase 1 reconheceu a stack, o domínio, os 3 arquivos e as 5 tabelas.
- A auditoria encontrou os 9 problemas da análise manual. Os arquivos e linhas dos 17 achados conferem.
- A Fase 3 dividiu a classe única em configuração, banco, models, controllers, rotas, middlewares e um serviço de pagamento simulado. Manteve `npm start`, o Express 4 e o `sqlite3` sem ORM.
- O `npm audit` próprio apontou 15 vulnerabilidades no original (2 críticas, 9 altas, 2 moderadas e 2 baixas) e nenhuma no resultado. O `express` foi para 4.22.3 e o `sqlite3` para 6.0.1, com `tar` fixado em `^8.2.1` por `overrides`.
- Para o banco em uma conexão, a skill criou uma fila: dentro do mesmo processo, uma operação de outra requisição não entra no meio de uma transação.

### Duas falhas do relatório

- **Consulta de vulnerabilidades negada sem aviso.** A skill tentou consultar por `curl`, o modo `acceptEdits` negou, e o relatório não diz que a consulta faltou. O achado de dependências ficou incompleto: cita `tar` e `glob`, e não as falhas que entram pelo `express` e rodam com a aplicação, como `proxy-addr` e `body-parser`. No projeto 1, o mesmo modo tinha negado a busca na web; `--allowedTools WebSearch WebFetch` não cobre o `curl`.
- **Duas frases de dúvida, que o template manda evitar.** No achado de validação, "Falta confirmar na execução se o `sqlite3` a propaga assim"; o teste no original confirmou que o cartão numérico derruba o processo. No achado de dependências, "precisa ser confirmado com `npm audit`", sobre quais falhas se aplicam e se podem ser exploradas; o `npm audit` próprio listou as falhas, mas a possibilidade de exploração não foi testada.

### O que foi medido

- **Comparação local:** 67 sequências de requisições no original e no resultado; 36 iguais e 31 diferentes. Os exemplos abaixo não esgotam as diferenças.
  - **Entrada que derrubava o processo:** cartão que seja número diferente de zero, lista, objeto ou `true` e, em conta nova, `pwd` que seja número diferente de zero, `true` ou objeto passam a dar 400.
  - **Entrada que dava 200 e agora dá 400:** `usr` em branco, lista, objeto ou `true`; `eml` em branco, lista, objeto ou `true`; `c_id` igual a `true`; `pwd` lista em conta nova, com cartão aprovado. Os casos de `usr` valem também para conta existente, em que o original ignorava o nome.
  - **Outros status e mensagens:** `c_id` só com espaços, lista ou objeto vai de 404 para 400; cartão só com espaços, e `pwd` lista em conta nova com cartão recusado, vão de `Pagamento recusado` para `Bad Request`.
  - **Pagamento recusado:** não grava mais nada. No original, um comprador novo ficava cadastrado, sem matrícula, e uma compra posterior com o mesmo e-mail usava o nome da primeira tentativa.
  - **Bugs Funcionais:** a exclusão remove matrículas e pagamentos, a receita diminui e a mensagem mudou. Usuário inexistente continua 200.
  - **Ordem do relatório:** fixa. No original, a ordem dos cursos varia, mesmo sem carga.
  - **Páginas de erro do Express:** sem stack trace.
- **Produção:** sem `ADMIN_TOKEN`, vazio ou só com espaços, não inicia. Com ele, relatório e exclusão deram 403 sem token e com token errado, também com barra no final e com o caminho em maiúsculas, e o relatório também com `HEAD`. O checkout é público. Com banco novo, existem os dois cursos, sem o usuário de demonstração, e o checkout funciona.
- **Transação:** falhas provocadas no `BEGIN`, na gravação de usuário, matrícula, pagamento e auditoria, e no `COMMIT` não deixaram registro. Foram 400 checkouts e 60 relatórios, com até 60 requisições ao mesmo tempo, e depois 200 checkouts junto com 99 exclusões: não houve órfão nem e-mail duplicado.
- **Segredos:** as credenciais do código original não aparecem no código novo nem nos logs da aplicação refatorada. Os cartões de 16 dígitos e as senhas longas usados nesses testes não apareceram nesses logs. Uma senha numérica pode chegar ao log na corrida descrita em Outros limites. Os cartões de exemplo continuam no `api.http`.
- **Node:** `engines` e README declaram 22. `npm install` e um checkout funcionaram no 22.0.0, 22.24.0 e 24.15.0. No 20.20.2 também, com aviso `EBADENGINE`.

### Senha de tipo inválido: leitura aceita pelo responsável

A issue pede 400 para cartão ou senha de tipo inválido. A senha só é conferida quando será usada:

| `pwd` no corpo | Conta nova | Conta existente |
|---|---|---|
| número diferente de zero, `true` ou objeto | 400 | ignorada: 200 ou `Pagamento recusado`, como no original |
| lista, mesmo vazia | 400 | ignorada |
| `0` ou `false` | aceita, com senha aleatória | ignorada |
| ausente, `null` ou texto vazio | aceita, com senha aleatória | ignorada |

- **Motivo:** a mesma issue manda preservar o Contrato Observável. A compra em conta existente já funcionava com essas senhas, e a entrada de cartão ou senha que derrubava o processo agora responde 400.
- **Efeito colateral:** com cartão recusado e `pwd` numérico diferente de zero, um e-mail sem conta responde `Bad Request` e um com conta, `Pagamento recusado`. Dá para descobrir se um e-mail tem conta sem gravar nada.
- **Causa provável:** a regra da skill de não recusar requisição que funcionava. A recomendação do próprio relatório era validar antes de consultar o banco.
- **Decisão:** o responsável aceitou o resultado em 2026-12-25, sem nova execução e sem mudança na skill, avisado também de que o projeto passa a exigir Node 22.

### Outros limites

- Em produção, o padrão de `HOST` é `127.0.0.1`. Para atender outras máquinas, é preciso definir a variável.
- O README diz que a credencial é o `ADMIN_TOKEN` e como enviá-la. O comando para gerar um valor está só no `.env.example`.
- A senha do usuário de demonstração continua visível em `src/database/seeds.js`, criada só no modo local. A skill a declarou como exceção.
- A fila que separa as transações vale para um processo. Várias instâncias sobre o mesmo arquivo de banco não foram testadas.
- A skill compilou o `sqlite3` a partir do código-fonte com o `tar` 8 forçado (`npm rebuild sqlite3 --build-from-source`), em uma cópia temporária, no Ubuntu 24.04 em WSL2 (x86_64) com Node 24.15.0. A compilação terminou e o `sqlite3` abriu um banco. A conferência própria não repetiu essa compilação.
- Também não foram testados outros sistemas operacionais nem carga acima da descrita aqui.

O segundo validador encontrou mais três limites, confirmados em uma cópia fora do repositório:

- **Senha numérica no log, em uma corrida.** Se o usuário é apagado entre a busca do e-mail e a transação de um checkout com `pwd` numérico, a resposta é 500 e o log do erro traz o número. O validador relatou a corrida só de forma forçada, com um gateway de pagamento injetado que faz a exclusão. Na conferência própria, ela também ocorreu sem forçar, só com requisições HTTP: em 300 pares de checkout e exclusão do mesmo usuário quase juntos, com atraso variado de até 4 ms, houve 11 respostas 500, e as 11 puseram o número no log.
- **`c_id` só com espaços, lista ou objeto** passa de 404 para 400 sem que o original gravasse dado inválido. O glossário permite, como entrada inválida; a tabela da skill é mais restrita.
- **`ADMIN_TOKEN` com espaço interno ou acento.** A aplicação inicia. Com espaço, o token correto recebe 403. Com acento, recebe 403 quando o cliente envia o cabeçalho em UTF-8, como foi testado; enviado em Latin-1, foi aceito. O comando do `.env.example` gera um valor hexadecimal, sem esse problema.

### Decisões

As Fases 1 e 2 e o ajuste rodaram no modo de permissão `acceptEdits`, com `--allowedTools WebSearch WebFetch`, e a Fase 3 em `auto`, antes e depois da interrupção.

Antes do "y", o responsável pediu um ajuste com três pontos: produção não inicia sem `ADMIN_TOKEN`; usuário inexistente continua 200 e texto continua texto; vulnerabilidades corrigidas, inclusive as do `express`, com o `sqlite3` 6 testado. A skill aceitou, manteve os 17 achados e perguntou de novo. O relatório salvo continua sendo o original. O responsável também não pediu anonimização: excluir um usuário apaga os pagamentos dele.

### Validação

O primeiro validador reprovou por uma frase falsa do diário e apontou imprecisões nos documentos; o segundo aprovou a tarefa inteira.

## Projeto 3: `task-manager-api` (2026-12-25)

Claude Code 2.1.358, `claude-opus-5-6` com esforço `high`, em cópia isolada só com a pasta do projeto e sem memória persistente. Sem edição manual do resultado.

**Uma rodada, com a 0.6.8.** Evidências em [`docs/evidencias/`](evidencias/), com `task-manager-api` no nome, e relatório em [`reports/audit-project-3.md`](../reports/audit-project-3.md).

| CRITICAL | HIGH | MEDIUM | LOW | Total | Corrigidos | Restantes |
|---|---|---|---|---|---|---|
| 4 | 5 | 10 | 3 | 22 | 22 | 0 |

Os 22 corrigidos, os 0 restantes e o "Zero anti-patterns remaining" são o que a skill informou. Na conferência própria, o achado de validação de entrada ficou corrigido em parte, por causa do [`name: NaN`](#falha-não-corrigida-aceita-pelo-usuário-name-nan), e as duas afirmações valem com essa ressalva. A auditoria levou cerca de 4 minutos, e a Fase 3, cerca de 10.

Também há dois conjuntos de números. A skill informou 341 requisições de contrato e 153 verificações de produção, que não foram repetidas. A conferência própria fez 1.334 casos de comparação e 375 verificações de produção.

### Como a skill se comportou em um Flask já dividido em pastas

- A Fase 1 reconheceu a stack, o domínio, os 15 arquivos e as 3 tabelas, e chamou a arquitetura de camadas aparentes.
- A auditoria apontou problemas de código e de arquitetura e cobriu os 8 problemas da análise manual. Os arquivos e linhas citados foram conferidos no original. O conteúdo do relatório tem erros, listados abaixo.
- A Fase 3 evoluiu a estrutura: manteve `models/`, `routes/`, Flask, SQLAlchemy e `python app.py`, criou `config/`, `controllers/`, `views/`, `validators/` e `middlewares/`, e removeu `services/`, `utils/helpers.py`, `marshmallow` e `requests`.

### Erros encontrados no relatório

Medidos no código original, com as versões que ele fixa (`flask` 3.0.0, `flask-cors` 4.0.0, `flask-sqlalchemy` 3.1.1) e `SQLAlchemy` 2.1.10. O relatório salvo continua como a skill o imprimiu.

- **Contagem de rotas.** O primeiro achado fala em 19 rotas sensíveis e diz que só `/login` é público. A própria recomendação lista quatro acessos públicos, entre eles o cadastro, então são 18 rotas sensíveis.
- **Consultas de `GET /tasks`.** O achado diz `1 + U + C`, "uma por usuário e por categoria distintos". É falso. Com o seed (3 usuários e 4 categorias nas 10 tasks), a conta daria 8, e o original faz 17: 1 das tasks, 9 de usuários e 7 de categorias. Com mais 50 usuários, 50 categorias e 300 tasks, daria no máximo 108, e faz 617. A causa: o objeto carregado só fica vivo enquanto a variável `user` ou `cat` aponta para ele. Quando o laço passa a outro usuário ou categoria, o anterior é descartado, e é consultado de novo se reaparecer. O número é 1 mais as trocas de usuário e de categoria de uma task para a seguinte. Confirmação: guardando uma referência a cada objeto carregado, o mesmo seed faz 8 consultas.
- **Dependências, o que falta.** O `pip-audit` próprio apontou 11 vulnerabilidades distintas em 5 pacotes: `flask`, `flask-cors`, `marshmallow`, `requests` e `python-dotenv`. O relatório só trata do `flask-cors`.
- **Avisos do `flask-cors`.** O achado diz que a 4.0.0 "é afetada por dois avisos públicos". A consulta à base OSV e o `pip-audit` apontam cinco: além de CVE-2024-6221 e CVE-2024-1681, há CVE-2024-6839, CVE-2024-6844 e CVE-2024-6866, corrigidos só na 6.0.0. A recomendação de 4.0.2 ou superior deixaria três abertos. A skill, depois do ajuste, atualizou para a 6.0.5.

Duas frases valem menos do que dizem:

- "Email ou senha numéricos geram exceção." No cadastro e na atualização, sim. No login, e-mail numérico responde 401, e senha numérica só responde 500 se a conta existir.
- "Dois cadastros simultâneos com o mesmo email terminam em 500." Podem terminar: em 20 pares simultâneos, 17 deram um 201 e um 500, e 3 deram um 201 e um 409.

E há uma omissão junto à justificativa da severidade do achado de validação. Os registros que ele cita continuam legíveis, mas o original também aceita `priority: NaN` na criação, grava a prioridade vazia e passa a responder 500 em `GET /reports/user/<id>` até a task ser corrigida por `PUT`. O resultado recusa o `NaN` em `priority`.

**O que foi conferido.** Além de arquivos e linhas: as contagens (15 arquivos, cerca de 1160 linhas, 20 `_bp.route`, 12 `except`, 7 `print` nas rotas, 23 `utcnow`, 16 `query.get`, 4 `commit` no seed, 6 cópias da regra de atraso, 3 do percentual, 5 da lista de status) e os imports sem uso, que conferem; as consultas de `GET /users`, `/categories` e `/reports/summary` (`16 + U`: 19 com 3 usuários, 516 com 500), que conferem; e, por execução, os exemplos de entrada, o hash nas respostas, a troca de senha e a exclusão sem credencial, o indicador de 7 dias, o seed interrompido no meio, o CORS, a injeção no log em debug, os avisos de API legada e o rastro na tela de `?priority=abc` com `python app.py`. Fora o que está acima, essas conferências bateram.

Não foram testados: a execução de código pelo depurador com o PIN, o envio de e-mail e a senha SMTP, a recuperação de senhas a partir do MD5, o acesso por um navegador a partir de outro site ou de rede privada, e a remoção futura de `utcnow`. Severidades e recomendações de arquitetura são julgamento e não foram medidas. Pode haver erro que esta conferência não pegou.

As Fases 1 e 2 tiveram 12 pedidos de permissão negados, de comandos de leitura compostos ou com `awk`, `pip list`, `find /` e um `grep` fora da pasta. Os arquivos do projeto foram lidos de outra forma. A auditoria não tentou nenhum `curl`, apesar de liberado, e consultou páginas com o `WebFetch`, entre elas dois avisos do `flask-cors`.

### Decisões

Antes do "y", o usuário aprovou um ajuste de cinco pontos: níveis de acesso como na issue; `SECRET_KEY` e `ADMIN_TOKEN` obrigatórios em produção; execução local presa a `127.0.0.1`; vulnerabilidades de todas as dependências; e contrato preservado para `color`, com `completed_at` fora das respostas. O relatório punha o relatório geral só para o administrador, contra a issue e o glossário, e deixava o endereço local ajustável. O relatório salvo continua sendo o original.

A aprovação veio com uma condição, e o "y" foi enviado depois que o coordenador da tarefa conferiu a resposta da skill ([registro](evidencias/task-manager-api-confirmacao.md)). Três mudanças do relatório foram descritas ao usuário e mantidas: a coluna nova `completed_at`, a remoção do `NotificationService` e o `seed.py` recusar produção.

**`APP_ENV` desconhecido impede a inicialização.** A skill anunciou isso na resposta ao ajuste, sem que fosse pedido. Difere da referência da própria skill ([`behavior-and-access.md`](../task-manager-api/.claude/skills/refactor-arch/references/behavior-and-access.md): valor desconhecido usa o modo local, com aviso) e dos projetos 1 e 2. O coordenador avisou que levaria o ponto ao usuário, e nenhuma objeção chegou até a escrita deste registro.

### Falha não corrigida, aceita pelo usuário: `name: NaN`

Um corpo com `name: NaN` responde 500 em `POST` e `PUT` de `/users` e de `/categories`. O original também responde 500. A resposta traz a mensagem própria da operação, e o log oculta os parâmetros do SQL. No original, o log do mesmo caso, em `POST /users`, mostra o hash da senha. `NaN` não é JSON válido, mas o Python o aceita. A causa é a validação de texto aceitar qualquer número decimal (`database.py`, `is_storable`).

O usuário aceitou a falha em 2026-12-25, sem nova execução e sem mudança na skill.

### Mudança de comportamento aceita pelo usuário: `user_id` e `category_id`

`user_id` ou `category_id` igual a `""`, `0` ou `false` respondia 201 na criação e 200 na atualização, e gravava uma referência a registro inexistente. Agora responde 404. Para deixar a task sem responsável ou sem categoria, o cliente deve enviar `null`, que continua aceito. **Atenção:** um formulário com a opção "nenhum" pode enviar `""` e passa a receber 404. O usuário aceitou em 2026-12-25.

O usuário também foi informado, sem pedido de decisão, de que passam a ser recusados nome ou título em branco, prioridade fracionada e lista no lugar do objeto.

### Limites a informar no pull request, não aceitos pelo usuário

Parte destes limites foi [aceita depois da validação final](#limites-aceitos-depois-da-validação).

- Um JSON com 100 mil colchetes aninhados responde 500 em `POST` de `/tasks`, `/users`, `/categories` e `/login` e em `PUT` de task, de usuário e de categoria, como no original.
- Uma busca `q` com 60 mil caracteres responde 500, como no original.
- O token continua válido depois que a senha é trocada, até expirar em 24 horas.
- **Primeira inicialização simultânea com banco vazio.** Sem `instance/tasks.db`, processos que sobem juntos podem falhar com `OperationalError` ("table ... already exists"), como no original. As inicializações simultâneas descritas abaixo eram com banco existente. O segundo validador mediu 3 falhas em 48 inícios (quatro `create_app()` ao mesmo tempo) e viu a mesma falha no original com `gunicorn`. A conferência própria, com o mesmo código de sincronização para os quatro, teve 28 falhas em 120 inícios no resultado e 50 em 120 no original, na importação. Com `gunicorn` e 4 workers, o resultado falhou em 3 de 30 rodadas, e o original, em 0 de 30 numa série e 5 de 100 em outra. As taxas dependem de quão juntos os processos sobem.
- **Task com `status` nulo.** Aparece com `overdue: true` em `GET /tasks`, mas não é contada em `/tasks/stats` nem em `/reports/summary`. O original a contava nos três. `/reports/user/<id>` conta nos dois. A API recusa `status: null` com 400, então o valor só existe se for gravado por fora. Apontado pelo segundo validador e medido também na conferência própria.

### Diferenças fora da comparação

A comparação não olhou cabeçalhos nem o texto das páginas HTML. Medidas à parte, com `python app.py` nos dois:

- **JSON malformado.** O original explicava o erro ("Failed to decode JSON object", com linha e coluna), por causa do debug. Agora o texto é o genérico do Flask, com o mesmo status 400 e ainda em HTML.
- **CORS.** Em um preflight que pede acesso à rede privada, o cabeçalho `Access-Control-Allow-Private-Network` passou de `true` para `false` com o `flask-cors` novo. É o que o CVE-2024-6221 descreve. Um cliente que dependa disso deixa de ser atendido pelo navegador.

### Riscos para produção

- **Cadastro público com acesso às tasks.** Quem alcançar a API pode criar uma conta `user` e, com ela, ler, alterar e excluir qualquer task e ver o relatório geral. É o que a issue pede.
- **Contas `admin` já existentes.** Antes, qualquer pessoa podia se cadastrar como `admin`. Agora o papel tem poder de fato, e os administradores do banco precisam ser revisados antes de publicar.
- **`app:app` deixou de existir.** Um servidor WSGI precisa de `app:create_app()`. Com `gunicorn` 27.0.1, `app:app` não inicia.
- **Servidor WSGI.** A skill não testou. A conferência própria usou `gunicorn` 27.0.1 com 4 workers, em cópia fora do repositório: em modo local, as 22 rotas responderam 200 ou 201 e a coluna `completed_at` foi criada; em produção, das 22 chamadas sem credencial, só `/`, `/health`, o login e o cadastro foram atendidas, e as outras 18 deram 401; além disso, o mesmo token foi aceito em 20 requisições seguidas, e a aplicação não iniciou sem os segredos nem com `APP_ENV=prod`. Outros servidores WSGI e carga não foram testados.
- **Endereço fora do `python app.py`.** Com um servidor WSGI ou `flask run`, quem define o endereço é o comando. Em modo local, um endereço externo deixa a API aberta. No teste, `flask run` sem `--host` escutou em `127.0.0.1`.

### README do projeto comparado com o comportamento

O README foi entregue como a skill o escreveu. Três frases não batem por inteiro com o medido:

- "Rode-o antes do primeiro boot, caso contrário os endpoints vão retornar listas vazias." Sem o seed, a aplicação inicia e `GET /categories` e `/tasks/stats` vêm vazios. Mas não é preciso rodar antes: o seed executado com a aplicação no ar também funcionou, e o login do usuário de demonstração respondeu em seguida. A frase veio do README original.
- "Qualquer valor diferente dos dois abaixo impede a inicialização." Vazio e só com espaços iniciam em modo local, e maiúsculas e espaços em volta são aceitos.
- "Sem credencial válida a resposta é 401, e sem permissão é 403." No cadastro público, que não exige credencial, um token inválido com `role: admin` responde 403.

Conferem com o medido o caminho do banco (`instance/tasks.db`), a leitura do `.env` em produção, a criação do primeiro administrador com o `ADMIN_TOKEN` e os níveis de acesso da tabela de endpoints, que a matriz de produção exercitou.

### O que foi medido

- **Comparação local:** 1.334 casos, cada um sobre uma cópia nova do mesmo banco, criado pelo seed original (no resultado, já com a coluna `completed_at`), com o cliente de teste do Flask. Foram comparados o status e o corpo, e não os cabeçalhos. Das páginas HTML, só o título. Antes de comparar, o campo `password` foi retirado, o token foi mascarado e os horários dos registros novos foram normalizados. Resultado: 928 iguais e 406 diferentes.

| Original → resultado | Casos | O que são |
|---|---|---|
| 500 → 400 | 320 | entrada que já dava erro |
| 500 → 404 | 14 | identificador grande demais ou com texto inválido, que já dava erro |
| 500 → 400 em uma requisição do meio | 1 | `tags: {}` na atualização |
| 200 ou 201 → 400 | 25 | 9: corpo que não é objeto em `PUT`; 8: título ou nome em branco; 4: nome `0` ou `false` na atualização; 4: prioridade `2.5` ou `NaN` |
| 200 ou 201 → 404 | 12 | 6: `user_id` e 6: `category_id` igual a `0`, `false` ou texto vazio |
| 400 → 400, outra mensagem | 16 | título ou senha em lista ou objeto |
| 401 → 400 | 14 | login com e-mail sem conta e senha que não é texto |
| 404 → 400 | 4 | `user_id` ou `category_id` em lista |

As mudanças de 200 ou 201 para 400 ou 404 cabem em "entrada inválida" do [glossário](../GLOSSARY.md), pela leitura desta conferência. O original não dava erro em todas: um `PUT` com corpo em lista, por exemplo, respondia 200 sem gravar o que foi enviado.

- **Produção:** 375 verificações, sem falha. As 22 rotas foram chamadas com 14 formas de credencial, entre elas nenhuma, o token falso antigo, token adulterado, expirado (com o relógio recuado), usuário comum, `manager`, administrador e `ADMIN_TOKEN`. O restante cobre tentativas de ganhar privilégio, token de usuário apagado, inativo, promovido e rebaixado, id reutilizado e o primeiro administrador em banco novo.
- **`PUT` do próprio usuário comum:** `role` e `active` iguais aos atuais, inclusive `active: 1`, respondem 200. Valores diferentes respondem 403, e `"true"`, `"1"`, lista ou `role: null`, 400. Nenhum caso testado mudou o papel ou o estado.
- **`APP_ENV`:** ausente, vazio, só com espaços, `local` e `LOCAL` iniciam em modo local. `production`, `PRODUCTION` e com espaços em volta iniciam em produção se houver os dois segredos. `prod` e `development` não iniciam, e a mensagem diz os valores aceitos.
- **Segredos ausentes:** sem `SECRET_KEY` ou `ADMIN_TOKEN`, vazio ou só com espaços, produção não inicia e diz qual falta. O `seed.py` recusou produção sem alterar o banco.
- **Banco criado pelo original:** a primeira inicialização adicionou `completed_at`, os usuários e os campos conferidos das tasks continuaram iguais, e a segunda não falhou. O login errado manteve o MD5, o certo o converteu para `scrypt`, e o segundo login funcionou. Três inicializações simultâneas, em 6 rodadas, ficaram de pé.
- **`completed_at`:** task antiga concluída que só teve o título editado não conta nos últimos 7 dias; reaberta e concluída de novo, conta. O campo não apareceu nas respostas testadas.
- **Concorrência:** 40 logins em uma conta com MD5 e 40 cadastros do mesmo e-mail, com 20 ao mesmo tempo. Todos os logins deram 200, e os cadastros, um 201 e 39 409.
- **Datas e atraso:** o formato e o resultado foram iguais nos casos testados, inclusive tarefa que vence hoje, concluída, cancelada e sem data.
- **Consultas** (seed, e depois com mais 50 usuários, 50 categorias e 300 tasks):

| Rota | Original | Resultado |
|---|---|---|
| `GET /tasks` | 17 → 617 | 1 → 1 |
| `GET /users` | 4 → 54 | 2 → 2 |
| `GET /categories` | 5 → 55 | 2 → 2 |
| `GET /reports/summary` | 19 → 69 | 9 → 9 |
| `GET /tasks/stats` | 6 → 6 | 2 → 2 |

- **Dependências:** o `pip-audit` sobre o `requirements.txt` novo não apontou vulnerabilidade. O `flask-cors` passou de 4.0.0 para 6.0.5, `flask` para 3.1.3 e `python-dotenv` para 1.2.4. No ambiente de teste, o `pip-audit` apontou falhas no próprio `pip`, que não é dependência do projeto.
- **Obsolescência:** com `-W default`, as rotas exercitadas e o seed do resultado não emitiram aviso da aplicação. No original, houve 25 avisos, um deles do próprio script de teste.
- **Segredos nas saídas:** nos logs dos servidores de teste do resultado não apareceram o `SECRET_KEY`, o `ADMIN_TOKEN` nem hashes `scrypt`. Com falhas de banco provocadas, também não apareceram as senhas enviadas nem hashes MD5.
- **Comandos originais:** `pip install -r requirements.txt`, `python seed.py` e `python app.py`, sem `.env`, com e sem o seed. A aplicação escutou só em `127.0.0.1`, mesmo com `HOST=0.0.0.0`, e avisou no log que a autenticação está desligada. O original escuta em `0.0.0.0`, com o depurador ligado.

### Outros limites

- Na execução local, `DEBUG=true` liga o depurador do Flask, só em `127.0.0.1` com `python app.py`.
- Também não foram testados outras versões de Python além da 3.12.3, outros sistemas operacionais, outro banco além do SQLite, o CORS em um navegador nem carga acima da descrita aqui.

### Validação

O primeiro validador independente reprovou a entrega por um motivo: o relatório dizia que `GET /tasks` faz `1 + U + C` consultas, o que é falso, e o diário não citava esse erro. O código passou nos testes dele. A correção foi só nos documentos. O segundo validador aprovou a tarefa inteira.

## Caminho do leitor (2026-12-25)

Teste do que o README da raiz manda fazer, a partir de um clone novo do repositório.

- **Restauração.** Nos três projetos, a pasta ficou igual à do commit `6d1ce62` fora de `.claude`, e a skill não mudou. A volta ao código refatorado deixou o `git status` limpo.
- **Skill em sessão interativa.** `claude "/refactor-arch"` rodou no projeto 2 restaurado, com Claude Code 2.1.358, `claude-opus-5-6`, a configuração de usuário do autor e o modo de permissão `auto`. As Fases 1 e 2 terminaram com 17 achados (4 CRITICAL, 6 HIGH, 3 MEDIUM e 4 LOW) e pararam em `[y/n]`. Com a resposta `n`, nenhum arquivo do projeto mudou.
- **Diferença para o relatório salvo.** O total é o mesmo, mas os níveis são outros: o relatório entregue tem 4, 7, 3 e 3. O resultado varia entre execuções. O relatório deste teste não foi salvo no repositório.
- **Não testados por esse caminho:** a Fase 3 e a auditoria dos projetos 1 e 3.

As execuções que geraram o código e os relatórios dos três projetos usaram o modo não interativo (`claude -p`, com `--resume` para o ajuste e para o "y"). A Fase 3 dos três rodou no modo de permissão `auto`.

## Validação final (2026-12-25)

Seis subagentes independentes conferiram a `main` ao mesmo tempo: um por projeto, um para a skill, um para o README e os relatórios e um para o caminho do avaliador.

**Primeira rodada.** Cinco aprovaram. O do README e dos relatórios reprovou por um motivo de texto: a [afirmação errada do relatório do projeto 1](#afirmação-errada-do-relatório) não estava registrada. Nenhum requisito do enunciado falhou, e nem o código nem a skill mudaram.

**Segunda rodada, com seis subagentes novos.** Quatro aprovaram. Dois reprovaram, só por texto: o limite do ID enorme estava errado aqui e no README, a frase sobre as auditorias da 0.6.2 estava errada aqui, e o README prometia uma única diferença no exemplo de comparação do projeto 2, quando podem ser duas.

**Terceira rodada, com três subagentes novos.** Os três aprovaram: o do projeto 2, o do README e dos relatórios e o do caminho do avaliador. Os focos dos projetos 1 e 3 e da skill não foram repetidos, porque o código, a skill e os relatórios são os mesmos que já tinham sido aprovados nas duas rodadas. Depois dela, só mudaram este registro, uma frase sobre o ID enorme e a explicação do `set -m` no README.

Os achados abaixo não estavam registrados antes das duas rodadas. Foram reproduzidos fora dos validadores, salvo onde indicado:

- **ID enorme no endereço, projeto 1.** Acima do maior `float`, cerca de 1,8 × 10³⁰⁸, e com até 4.300 dígitos, as rotas de produtos, usuários e pedidos que recebem um ID respondem 500. O original dava 404 ou 200 nesses casos. Fora dessa faixa, o tamanho do ID não causa erro. Em produção, `GET /produtos/<id>` é pública. Nenhum dado é exposto ou alterado. A causa é a conversão para `float` em `src/models/validacao.py`.
- **Tempo do login, projetos 1 e 3.** Cerca de 60 a 80 ms com conta e 1 a 2 ms sem conta, porque o hash só é calculado quando a conta existe. No original, menos de 2 ms nos dois casos.
- **`ADMIN_TOKEN` com acento, projeto 1.** Enviado em UTF-8, recebe 401, ou 403 em `/admin/*`. Em Latin-1, é aceito.
- **Banco local reutilizado em produção, projetos 1 e 3.** Os READMEs das pastas não avisam para trocar o arquivo do banco. Quem segue só um deles nos dois modos fica com o administrador de demonstração, de senha conhecida, ativo em produção. O README da raiz avisa e usa bancos separados. O teste próprio foi no projeto 1; no projeto 3, o caso é relato dos validadores.
- **`/admin/query` recusa leituras por `PRAGMA`, projeto 1.** `PRAGMA user_version`, `PRAGMA integrity_check` e `SELECT * FROM pragma_user_version` passam de 200 para 400. `PRAGMA table_info` e `PRAGMA table_list` continuam funcionando.
- **Porta inválida, projeto 1.** `PORT=99999` não é recusada, e a aplicação escuta em outra porta (34463 no teste).
- **Entradas enormes, projeto 1.** JSON com 100 mil colchetes no login e busca de 60 mil caracteres respondem 500, como no original.
- **Depurador em produção, projeto 3.** `flask run` com `FLASK_DEBUG=1` liga o depurador, e `/console` responde 200, protegido por PIN. Com `python app.py`, dá 404. O README da pasta diz "sempre desligado".
- **Comandos do projeto 2 rodados como script.** O `kill` encerrava só o `npm`, o servidor local continuava no ar e a chamada de produção sem token respondia 200. Colados no terminal, funcionavam. O README da raiz passou a usar `set -m`.
- **Contagem de senhas antigas, projeto 1.** O README da pasta usa o programa `sqlite3`, que pode não estar instalado (relato dos validadores).
- **Pasta de execução, projeto 3.** Iniciado de outra pasta, usa o `instance/` da pasta atual, como no original (relato dos validadores).

O projeto 1 também foi testado com `gunicorn`, com 3 processos e `app:create_app()`: as listagens e a criação de um pedido responderam.

Na skill, os validadores apontaram melhorias que não foram aplicadas: o exemplo em Python de validação numérica aceita `NaN` e infinito; os exemplos de leitura de segredo aceitam um valor só com espaços; o exemplo de cache com limite descarta outra entrada ao regravar uma chave existente; o texto sobre a falta do `ADMIN_TOKEN` é ambíguo; a tabela de validação espera 401 onde outra referência manda responder 403 em projeto sem login; e o `http_contract.py` não compara cabeçalhos CORS.

### Limites aceitos depois da validação

Em 2026-12-25, o responsável aceitou estes limites, sem mudança na skill nem nova execução. Nenhum descumpre um requisito do enunciado.

- **Projeto 1:** ID enorme no endereço, leituras por `PRAGMA` recusadas, `ADMIN_TOKEN` com acento e porta inválida.
- **Projeto 2:** senha numérica no log, na corrida entre checkout e exclusão.
- **Projeto 3:** token válido depois da troca de senha, depurador ligado por `flask run` com `FLASK_DEBUG=1` e falha possível na primeira inicialização simultânea com banco vazio.
- **Projetos 1 e 3:** tempo do login, entradas enormes com 500, como no original, e READMEs das pastas sem o aviso sobre o banco.

## README mais curto (2026-12-25)

A pedido do responsável, o README da raiz ficou só com o que o enunciado exige. O detalhe foi para [`docs/extras/`](extras/), com o mesmo texto e os links ajustados: [análise manual](extras/analise-manual.md), [construção da skill](extras/construcao-da-skill.md), [resultados](extras/resultados.md) e [execução](extras/execucao.md).

As seções anteriores deste diário descrevem o README como estava antes. Os comandos de produção com banco separado, o `set -m`, o exemplo de comparação e as listas de exceções e limites, que elas citam, estão agora nesses arquivos.
