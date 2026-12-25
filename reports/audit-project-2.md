```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express
Files:   3 analyzed | ~180 lines of code
Not read: none
```

## Summary
CRITICAL: 4 | HIGH: 7 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] God Class: `AppManager` concentra toda a aplicação
File: src/AppManager.js:4-139, src/utils.js:1-25

Description: `AppManager` abre o banco, cria as tabelas, insere os seeds, declara as três rotas, valida a entrada, decide o pagamento, calcula a receita, executa o SQL e monta as respostas. O checkout (linhas 28-78) e o relatório (linhas 80-129) fazem tudo isso dentro do handler da rota. `utils.js` reúne outros assuntos sem relação: configuração, cache e hash de senha.

Impact: A regra de aprovação do pagamento e o cálculo da receita não podem ser testados sem subir as rotas e o banco. Qualquer mudança em usuários, cursos ou pagamentos passa pela mesma classe, com risco de quebrar as outras partes.

Recommendation: Separar em configuração, conexão e schema, Models por entidade, Controllers para o fluxo, Routes para o HTTP e middlewares. `app.js` fica só com a montagem. As rotas, os campos e as respostas não mudam.

### [CRITICAL] Rotas administrativas sem controle de acesso
File: src/AppManager.js:80, src/AppManager.js:131

Description: `GET /api/admin/financial-report` devolve a receita por curso, com o nome de cada aluno e o valor pago. `DELETE /api/users/:id` apaga qualquer usuário. Nenhuma das duas verifica credencial, e o projeto não tem login nem middleware de autenticação.

Impact: Quem alcançar o servidor lê os dados financeiros de todos os alunos e pode apagar contas em sequência, com `DELETE /api/users/1`, `/2`, `/3`.

Recommendation: Criar um middleware que exija, em produção, um token de administrador lido do ambiente (`ADMIN_TOKEN`) nas duas rotas. Em modo local elas continuam abertas, com aviso no log. O checkout continua público. Sugestão para depois, fora desta refatoração: criar um login, porque hoje um checkout com o e-mail de outra pessoa gera matrícula na conta dela, sem conferir a senha.

### [CRITICAL] Senhas sem proteção adequada
File: src/utils.js:17-23, src/AppManager.js:18, src/AppManager.js:68

Description: `badCrypto` repete os dois primeiros caracteres do base64 da senha e corta o resultado em 10. O "hash" é, portanto, o mesmo par de caracteres repetido cinco vezes, sem salt. O seed grava a senha do usuário `Leonan` em texto puro. Quando o cliente não envia `pwd`, o checkout usa uma senha padrão fixa (`***`).

Impact: Só os 12 primeiros bits da senha contam, então há no máximo 4096 resultados possíveis. `senhaforte` e `senhafraca` geram o mesmo valor. Uma cópia do banco revela o início de cada senha, e todas as contas criadas sem senha compartilham a mesma, visível no código.

Recommendation: Usar `crypto.scrypt`, nativo do Node, com salt aleatório por usuário. Sem `pwd`, continuar aceitando o pedido, mas gravar uma senha aleatória inutilizável. Manter o usuário de demonstração só no modo local, com o novo hash.

### [CRITICAL] Número do cartão e chave do gateway gravados no log
File: src/AppManager.js:45

Description: A cada checkout, o `console.log` escreve o número completo do cartão (`cc`) e a `config.paymentGatewayKey` na mesma linha, em texto puro.

Impact: Quem tiver acesso ao terminal, aos arquivos de log ou a um coletor de logs obtém os cartões de todos os compradores e a chave do gateway. Até as compras recusadas ficam registradas, porque o log vem antes da decisão.

Recommendation: Remover o cartão e a chave do log. Registrar apenas dados não sensíveis, como o curso e o resultado do pagamento.

### [HIGH] Credenciais fixas no código
File: src/utils.js:2-5

Description: `config` traz usuário e senha de banco (`dbPass`, `senh***`), a chave do gateway (`paymentGatewayKey`, `pk_l***`) e a conta de SMTP. `dbUser`, `dbPass` e `smtpUser` não são lidos em nenhum ponto de `src`. A chave do gateway só aparece no log da linha 45 de `AppManager.js`, porque o pagamento é simulado.

Impact: Os nomes sugerem produção (`_prod_`, `pk_live_`), e quem lê o repositório recebe os valores. A severidade é HIGH, e não CRITICAL, porque nada no código mostra esses valores abrindo um serviço real, e a sequência da chave parece um valor de exemplo.

Recommendation: Remover as credenciais sem uso e ler do ambiente, em um módulo de configuração, os segredos que o projeto usar. Em produção, a aplicação não sobe se faltar um segredo obrigatório. Se algum desses valores for real, troque-o no provedor, porque ele já foi exposto.

### [HIGH] Functional Bug: apagar usuário deixa matrículas e pagamentos órfãos
File: src/AppManager.js:131-137, src/AppManager.js:12-15

Description: O `DELETE` remove só a linha de `users`. A própria resposta admite o defeito: "as matrículas e pagamentos ficaram sujos no banco". As tabelas não têm chave estrangeira que impeça isso.

Impact: O relatório passa a mostrar o aluno como `Unknown`. Além disso, `users.id` não usa `AUTOINCREMENT`, então o SQLite pode reaproveitar o identificador. Com os seeds, ao apagar o usuário 1 e fazer um checkout com e-mail novo, o comprador recebe o id 1 e herda a matrícula e o pagamento de `Leonan`.

Recommendation: Apagar pagamentos, matrículas e usuário na mesma transação e corrigir a mensagem da resposta, que deixa de descrever o defeito. **Atenção:** os valores pagos por esse usuário também saem da receita do relatório. Se o histórico financeiro precisar ser mantido, a alternativa é anonimizar o usuário em vez de apagar. Avise antes de responder "y" se preferir esse caminho.

### [HIGH] Checkout em várias gravações sem transação
File: src/AppManager.js:40, src/AppManager.js:46-48, src/AppManager.js:50-63, src/AppManager.js:69-72

Description: O checkout grava usuário, matrícula, pagamento e auditoria em comandos independentes, sem `BEGIN` nem `ROLLBACK`. O usuário é gravado (linha 69) antes de o pagamento ser decidido (linhas 46-48). A busca por e-mail (linha 40) e a criação do usuário (linha 69) também são passos separados, sem proteção contra outra requisição no intervalo.

Impact: Um cartão recusado com e-mail novo deixa uma conta criada sem compra. Se o `INSERT` do pagamento falhar, a matrícula já existe e o aluno fica com o curso sem pagamento registrado. Dois checkouts simultâneos com o mesmo e-mail novo podem criar dois usuários.

Recommendation: Decidir o pagamento antes de gravar e executar as gravações em uma única transação, com `ROLLBACK` em caso de erro. Como a conexão é única, as transações precisam ser enfileiradas para não se misturarem. Sugestões para depois, por serem regras que o projeto não define: e-mail único na tabela e bloqueio de matrícula repetida no mesmo curso.

### [HIGH] Validação de entrada insuficiente no checkout
File: src/AppManager.js:29-35, src/AppManager.js:46, src/AppManager.js:68

Description: A linha 35 só verifica se `usr`, `eml`, `c_id` e `card` são valores "verdadeiros", sem checar o tipo nem texto em branco. `cc.startsWith` supõe que o cartão é texto, e `Buffer.from(pwd)`, dentro de `badCrypto`, não aceita número.

Impact: `"usr": "   "` passa e grava um usuário com nome em branco. `"card": 4111222233334444`, sem aspas, causa um `TypeError` dentro do callback do banco, fora do tratamento de erros do Express, e o cliente fica sem resposta. O mesmo ocorre com `"pwd": 123` em um e-mail novo. Uma exceção não capturada encerra o processo do Node por padrão. Falta confirmar na execução se o `sqlite3` a propaga assim.

Recommendation: Validar tipo e texto em branco antes de consultar o banco e responder 400 com a mensagem atual, `Bad Request`. Não exigir formato de e-mail ou de cartão. `pwd` continua opcional.

### [HIGH] Dependências concretas criadas dentro da classe
File: src/AppManager.js:2, src/AppManager.js:7, src/AppManager.js:45-46, src/app.js:8-10

Description: O construtor cria o próprio `sqlite3.Database`, e a classe importa diretamente a configuração, o cache e o hash de `utils`. A cobrança, simulada pelo prefixo do cartão, está escrita no meio do fluxo de matrícula.

Impact: Não há como testar o checkout com outro banco ou forçar um pagamento recusado sem alterar a classe. Adotar um gateway real exigiria reescrever a rota.

Recommendation: Receber a conexão, os Models e o serviço de pagamento pelo construtor e montar tudo no ponto de entrada. Isolar a cobrança em um serviço cujo nome deixe clara a simulação.

### [HIGH] Estado global mutável
File: src/utils.js:9-15, src/AppManager.js:59

Description: `globalCache` é um objeto do módulo alterado em cada checkout por `logAndCache`, com uma chave `last_checkout_<id>` por usuário. Ele não tem limite nem expiração, e nenhum ponto do código lê o conteúdo.

Impact: A memória cresce com o número de compradores, sem benefício algum. Uma funcionalidade nova que passe a ler esse objeto dependerá de um estado compartilhado entre requisições e perdido a cada reinício.

Recommendation: Remover o cache e a função `logAndCache`. Se um cache for necessário no futuro, criá-lo com limite, expiração e injeção explícita.

### [HIGH] Configuração insegura por padrão
File: src/app.js:12, src/utils.js:6, src/AppManager.js:7

Description: `app.listen(config.port)` não informa o endereço, e nesse caso o Node escuta em todas as interfaces de rede. A porta `3000` e o banco `:memory:` estão fixos no código, sem leitura do ambiente nem distinção entre modo local e produção.

Impact: Ao rodar `npm start` em uma rede compartilhada, a API fica acessível a outras máquinas, embora o README indique apenas `localhost`. O problema se agrava com as rotas administrativas abertas. Mudar a porta ou guardar os dados em disco exige editar o código.

Recommendation: Criar um módulo de configuração com `APP_ENV`, porta, endereço e caminho do banco lidos do ambiente. O modo local escuta só em `127.0.0.1`. Os padrões atuais, porta 3000 e banco em memória, continuam valendo.

### [MEDIUM] Erros ignorados e sem tratamento central
File: src/AppManager.js:38, src/AppManager.js:57-60, src/AppManager.js:92-93, src/AppManager.js:104-115, src/AppManager.js:133-135, src/app.js:5-10, src/app.js:13, src/utils.js:13

Description: Cada callback trata o erro à sua maneira, e vários o ignoram. A exclusão e a auditoria respondem sucesso mesmo se o SQL falhar. A linha 38 devolve 404 para uma falha do banco. No relatório, um erro ao buscar matrículas quebra em `enrollments.length`, e um erro ao buscar o pagamento vira `paid: 0`. Não há middleware de erro, e os registros usam `console.log`, sem nível.

Impact: O administrador pode receber "Usuário deletado" sem que nada tenha sido apagado, ou um relatório com receita menor que a real, sem nenhum aviso. Quem mantém o sistema não encontra a causa, porque nenhum desses erros é registrado.

Recommendation: Propagar os erros até um middleware central que registre o detalhe no log e devolva uma mensagem genérica. As mensagens e os status que já existem para cada etapa são mantidos. As falhas hoje ignoradas passam a responder 500.

### [MEDIUM] Consultas N+1 no relatório financeiro
File: src/AppManager.js:83, src/AppManager.js:89-92, src/AppManager.js:102-106

Description: O relatório consulta os cursos, depois as matrículas de cada curso e, para cada matrícula, o usuário e o pagamento. O fim é controlado por contadores manuais (`coursesPending`, `enrPending`), com o bloco de encerramento repetido nas linhas 96-98 e 119-121.

Impact: São `1 + C + 2×M` consultas, com C cursos e M matrículas. Com 50 cursos e 10.000 matrículas, são 20.051 consultas por acesso. A ordem dos cursos e dos alunos depende de qual callback termina primeiro e pode variar entre chamadas.

Recommendation: Usar uma única consulta com `LEFT JOIN`, ordenada por curso e matrícula, e agrupar o resultado no Model. O formato da resposta não muda, incluindo cursos sem alunos e o texto `Unknown`.

### [MEDIUM] Dependências indiretas obsoletas e com falhas conhecidas
File: package.json:11, package-lock.json:2021-2031, package-lock.json:2113-2117, package-lock.json:827-831

Description: `sqlite3` 5.1.7 depende diretamente de `tar`, travado na versão 6.2.1. `glob` 7.2.3 entra pela cadeia opcional do `node-gyp`. O lockfile marca as duas versões como obsoletas e avisa que contêm falhas de segurança divulgadas, já corrigidas nas versões atuais.

Impact: Quem instala o projeto recebe pacotes sem suporte e com falhas conhecidas. A severidade é MEDIUM porque o código da aplicação não importa nenhum dos dois. Quais falhas se aplicam, e se podem ser exploradas aqui, precisa ser confirmado com `npm audit`.

Recommendation: Rodar `npm audit` antes e depois. Atualizar o `sqlite3` para uma versão que elimine as falhas ou, se não houver uma compatível, fixar versões corrigidas com `overrides` no `package.json`. O driver continua o mesmo.

### [LOW] Nomes que não comunicam
File: src/AppManager.js:4, src/AppManager.js:26, src/AppManager.js:29-33, src/AppManager.js:52, src/AppManager.js:89, src/AppManager.js:102

Description: O checkout usa `u`, `e`, `p`, `cid` e `cc`, e o relatório usa `c` e `enr`. `self` e `this` se alternam para o mesmo objeto, e `AppManager` não diz o que a classe faz.

Impact: Quem lê a linha 69 precisa voltar à linha 29 para descobrir o que significa `[u, e, hash]`.

Recommendation: Usar nomes completos no código, como `name`, `email`, `courseId` e `cardNumber`. Os campos recebidos do cliente (`usr`, `eml`, `pwd`, `c_id`, `card`) não mudam.

### [LOW] Valores mágicos nas regras
File: src/AppManager.js:21, src/AppManager.js:46, src/AppManager.js:48, src/AppManager.js:108, src/utils.js:19-22

Description: O prefixo `"4"` decide se o pagamento é aprovado, sem nada que indique a simulação. Os status `PAID` e `DENIED` estão escritos como texto em vários pontos, e `badCrypto` usa `10000`, `2` e `10` sem explicação.

Impact: Um erro de digitação em um status faria a receita ignorar pagamentos sem gerar erro. Quem lê a linha 46 não sabe se o `"4"` é regra de negócio ou teste.

Recommendation: Criar constantes para os status, junto do Model de pagamento, e para o prefixo aprovado, dentro do serviço simulado. Os números de `badCrypto` somem com a troca do hash.

### [LOW] Código morto
File: src/utils.js:10, src/utils.js:25, src/AppManager.js:2, src/AppManager.js:104

Description: `totalRevenue` é declarado, exportado e importado, mas nunca usado nem atualizado. `globalCache` é exportado sem que ninguém o importe. A consulta da linha 104 busca `email`, que não entra no relatório.

Impact: `totalRevenue` sugere um total de receita mantido pelo sistema, mas vale sempre zero. Quem confiar nele obterá um número errado.

Recommendation: Remover a variável, as exportações sem uso e a coluna `email` da consulta do relatório.

```
================================
Total: 17 findings
================================
```
