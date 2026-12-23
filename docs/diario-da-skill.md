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
| Projeto com login e sem papéis ficou sem nível Administrador: qualquer conta lia o relatório financeiro em produção | Nesse caso, as rotas de Administrador aceitam só o `ADMIN_TOKEN` em produção, sem criar papéis |
| Ao centralizar o tratamento de erros, três mensagens próprias de falha no banco viraram uma genérica | As falhas internas entram na sequência gravada, provocadas nas duas versões, e cada mensagem é mantida |
| Um horário com fuso passou a ser recusado com base em uma suposição | Recusar uma requisição que funcionava exige evidência explícita. Sem ela, vira sugestão. A regra precisou ir também para as referências da Fase 2, porque o relatório já recomendava a mudança |
| A contagem de arquivos SQL era ambígua | Arquivos SQL que criam ou alteram o banco contam como código |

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

A validação da 0.5.3 deixou duas ressalvas, levadas ao responsável no pull request:

- **Um centavo no projeto em PHP.** Ao usar o mesmo cálculo na previsão e na cobrança, o valor previsto do relatório muda um centavo em cerca de 0,5% dos casos aleatórios. O novo valor coincide com o cobrado.
- **404 no lugar de 400.** Uma referência a registro inexistente recebe o status que o projeto já usa nessa situação, e não sempre 400.

Sem a skill, um pedido equivalente em texto passou em 19 das 43 verificações. Ele também corrigiu a maior parte dos problemas, então a diferença está sobretudo na pausa para aprovação, no formato, na proteção em produção e na documentação.
