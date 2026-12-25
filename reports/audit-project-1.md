```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~780 lines of code
Not read: none
```

## Summary
CRITICAL: 5 | HIGH: 10 | MEDIUM: 11 | LOW: 3

## Findings

### [CRITICAL] SQL injection nas consultas montadas por concatenação
File: models.py:47-50, models.py:57-61, models.py:109-111, models.py:126-129, models.py:140, models.py:148-151, models.py:155, models.py:157-161, models.py:163-166, models.py:289-297

Description: `models.py` monta 19 comandos SQL por concatenação. Os dez citados recebem texto do cliente sem conversão de tipo: `nome`, `descricao`, `categoria`, `email`, `senha`, `termo`, `produto_id` e `usuario_id`. Os outros nove (linhas 28, 68, 92, 174, 188, 192, 220, 224 e 279-281) seguem o mesmo padrão frágil. Eles não são exploráveis hoje, porque usam inteiros convertidos pela rota, valores vindos do banco ou um status conferido em lista. A busca `grep -nE "\+ ?str\(|' ?\"? ?\+" models.py` ajuda a localizar todos.

Impact: Um `POST /login` com email `admin@loja.com' --` e qualquer senha entra como administrador. Um `PUT /produtos/1` com `descricao` igual a `x' --` elimina o `WHERE` e altera a descrição de todos os produtos. Um nome legítimo com apóstrofo quebra o cadastro com erro 500.

Recommendation: Trocar os 19 comandos por consultas parametrizadas com `?`. Na busca, montar apenas as cláusulas fixas e passar os valores como parâmetros.

### [CRITICAL] Rotas administrativas abertas executam SQL arbitrário e apagam o banco
File: app.py:47-57, app.py:59-78

Description: `POST /admin/query` executa qualquer SQL recebido no corpo da requisição, e `POST /admin/reset-db` apaga as quatro tabelas. Nenhuma das duas verifica credencial.

Impact: Qualquer pessoa que alcance o servidor pode ler as senhas, mudar preços, promover usuários a `admin` ou destruir todos os dados com uma única requisição.

Recommendation: Exigir credencial de administrador nas duas rotas em produção. Lá, `/admin/query` fica desligada por padrão e só funciona com habilitação explícita por variável de ambiente.

### [CRITICAL] Operações sensíveis sem autenticação nem autorização
File: app.py:14-16, app.py:18-19, app.py:23-26, app.py:28, controllers.py:176-180, controllers.py:195-203

Description: O login confere a senha, mas não emite credencial, e nenhuma rota exige uma. Ficam abertos o cadastro, a alteração e a exclusão de produtos, a listagem e a consulta de usuários, todos os pedidos, a mudança de status e o relatório de vendas. `criar_pedido` aceita o `usuario_id` do corpo e `listar_pedidos_usuario` aceita o da URL, sem comparar com quem está chamando. O campo `tipo` (`admin` ou `cliente`) existe, mas nunca é consultado para autorizar algo.

Impact: Um visitante pode mudar o preço de um produto, comprar e depois aprovar o próprio pedido. Também pode ler as compras de qualquer cliente ou criar pedidos em nome de outra pessoa.

Recommendation: Fazer o login devolver também um token assinado com expiração e criar middlewares de autenticação e de administrador, aplicados em produção. Catálogo, usuários, lista geral de pedidos, status e relatório exigem administrador. Criar e consultar os próprios pedidos exige o token do usuário correspondente. Consulta de produtos, cadastro, login e `/health` continuam públicos.

### [CRITICAL] Senhas armazenadas e comparadas em texto puro
File: models.py:109-111, models.py:126-129, database.py:75-83

Description: `criar_usuario` grava a senha como foi recebida, a carga inicial faz o mesmo e `login_usuario` compara o texto diretamente no `WHERE`.

Impact: Uma cópia do arquivo `loja.db` entrega a senha de todos os clientes, que muitas vezes é a mesma usada em outros serviços.

Recommendation: Gravar hash com `werkzeug.security`, que já vem com o Flask, e verificar a senha fora do SQL. Converter também as senhas em texto puro que já existirem no banco.

### [CRITICAL] Senhas devolvidas nas respostas da API
File: models.py:83, models.py:99, controllers.py:130-132, controllers.py:138-140

Description: `get_todos_usuarios` e `get_usuario_por_id` incluem o campo `senha`, e os controllers devolvem o dicionário inteiro.

Impact: Um `GET /usuarios` entrega email e senha de todas as contas, inclusive a do administrador, a qualquer visitante.

Recommendation: Criar um serializador de usuário com lista explícita de campos públicos, sem `senha`.

### [HIGH] Configuração insegura por padrão
File: app.py:8-9, app.py:88, database.py:5

Description: O modo debug está ligado no código, o servidor de desenvolvimento escuta em `0.0.0.0`, o CORS aceita qualquer origem e o caminho do banco e a porta são fixos.

Impact: Um erro não tratado mostra o traceback e trechos do código a quem o provocar. Isso acontece, por exemplo, com `POST /admin/query` e corpo `null`. O CORS aberto permite que qualquer site leia a API pelo navegador de quem tem acesso à rede. O debug também habilita o console interativo do Werkzeug. A severidade ficou em HIGH porque o console é protegido por PIN, e o alcance dessa proteção precisa ser confirmado na versão instalada.

Recommendation: Criar um módulo de configuração lido do ambiente, com debug desligado, host `127.0.0.1` e origens de CORS explícitas em produção.

### [HIGH] Segredo e credenciais fixos no código
File: app.py:7, controllers.py:289, database.py:76-78

Description: A `SECRET_KEY` (`minh***`) está escrita em dois arquivos. A carga inicial cria um administrador e dois clientes com senhas literais (`***`) em qualquer ambiente.

Impact: Quem lê o repositório conhece a conta `admin@loja.com` de toda instalação nova. A severidade é HIGH porque nada no código assina dados com a chave hoje. Ela se tornará crítica quando assinar os tokens de login.

Recommendation: Ler a chave do ambiente, impedir a subida em produção se ela faltar e trocar o valor exposto. Criar os usuários de demonstração apenas em modo local, com hash.

### [HIGH] `/health` revela segredo e detalhes internos
File: controllers.py:285-289

Description: A rota pública de saúde devolve `secret_key`, `db_path` e `debug`. Os valores são literais, não lidos da configuração: a resposta afirma `"ambiente": "producao"` mesmo com o debug ligado.

Impact: Qualquer visitante obtém a chave da aplicação e o nome do arquivo do banco, e o monitoramento recebe dados que podem ser falsos. A severidade é HIGH, e não CRITICAL, porque a chave ainda não protege nada.

Recommendation: Remover `secret_key`, `db_path` e `debug` da resposta e obter `ambiente` e `versao` da configuração.

### [HIGH] God Files reúnem todos os domínios
File: models.py:1-314, controllers.py:1-292

Description: `models.py` concentra SQL, regras de estoque e desconto e formatação de produtos, usuários, pedidos e relatórios. `controllers.py` reúne o fluxo HTTP desses mesmos domínios, mais a verificação de saúde. A severidade é HIGH porque o roteamento fica em outro arquivo.

Impact: Uma mudança na regra de desconto mexe no mesmo arquivo que faz login e baixa de estoque, o que aumenta o risco de regressão e de conflito entre desenvolvedores.

Recommendation: Separar models, controllers e rotas por domínio (produtos, usuários, pedidos, relatórios, administração) e deixar em `app.py` só a montagem da aplicação.

### [HIGH] Conexão única e global compartilhada entre requisições
File: database.py:4, database.py:7-11

Description: `get_db` guarda uma conexão SQLite na variável global `db_connection` e desliga a proteção do driver com `check_same_thread=False`. Todas as requisições usam a mesma conexão e, portanto, a mesma transação.

Impact: O `commit` de um cliente pode confirmar escritas incompletas de outro, e a falha só aparece com uso simultâneo.

Recommendation: Abrir uma conexão por requisição, guardada no contexto do Flask e fechada ao final. Separar a criação das tabelas e a carga inicial da função de conexão.

### [HIGH] Acoplamento direto ao banco e às notificações
File: models.py:1, controllers.py:3, app.py:4, controllers.py:208-210, controllers.py:247-250

Description: As funções de `models.py` buscam a conexão concreta chamando `get_db()` internamente. O envio simulado de email, SMS e push está escrito no meio dos controllers de pedido.

Impact: Não dá para testar o cálculo de um pedido sem o banco real, nem ligar um provedor de email sem alterar o fluxo de criação do pedido.

Recommendation: Passar a conexão aos models por parâmetro ou construtor. Isolar as notificações em um serviço com nome que deixe a simulação clara, montado no ponto de entrada.

### [HIGH] SQL e regras em rotas e controllers
File: app.py:49-55, app.py:66-75, controllers.py:242-243, controllers.py:266-274

Description: As rotas administrativas e o `health_check` executam SQL diretamente, e a lista de status válidos do pedido está dentro do controller.

Impact: Uma mudança em tabela exige procurar SQL em três arquivos. A regra de status só vale para quem passa por essa rota HTTP.

Recommendation: Mover as consultas e a regra de status para os models, deixando nos controllers apenas o fluxo.

### [HIGH] Pedido gravado sem rollback nem proteção contra concorrência
File: models.py:139-168, app.py:51-55

Description: `criar_pedido` insere o pedido, os itens e baixa o estoque sem `rollback` em caso de erro. O estoque é conferido em um comando e baixado em outro, sem condição no `UPDATE`. O `reset_database` também faz quatro exclusões sem `rollback`.

Impact: Um item com `produto_id` igual a `"1 --"` falha depois do `INSERT` do pedido. O registro fica pendente na conexão compartilhada, e o próximo `commit` de qualquer cliente grava um pedido sem itens. Duas compras simultâneas da última unidade também podem ser aceitas.

Recommendation: Usar uma transação por operação, com `rollback` em erro. Baixar o estoque com `UPDATE ... WHERE estoque >= ?` e conferir se a linha foi alterada.

### [HIGH] Pedido aceita quantidade negativa e usuário inexistente
File: controllers.py:195-203, models.py:139-146

Description: `criar_pedido` só confere se `usuario_id` e `itens` foram enviados. Não valida se a quantidade é um inteiro positivo, se os campos do item existem ou se o usuário existe. A severidade é HIGH porque a entrada corrompe dados.

Impact: Um item do produto 1 com quantidade `-2` passa na checagem de estoque, gera um pedido com total negativo e aumenta o estoque em 2. O `usuario_id` 999 cria um pedido sem dono. Um item sem `quantidade` responde 500.

Recommendation: Validar os itens antes de gravar, exigindo `produto_id` e quantidade inteira maior que zero, e recusar usuário inexistente, sempre com resposta 400.

### [HIGH] Functional Bug: Produto repetido no pedido ultrapassa o estoque
File: models.py:139-146, models.py:163-166

Description: O estoque é conferido item a item antes de qualquer baixa. Se o mesmo produto aparece duas vezes na lista, cada linha é comparada com o estoque cheio. A própria mensagem "Estoque insuficiente" mostra que a venda deveria ser barrada.

Impact: Com 10 notebooks em estoque, um pedido com duas linhas de 6 unidades é aceito e deixa o estoque em -2. A loja vende o que não tem.

Recommendation: Somar as quantidades por produto antes de conferir o estoque, mantendo as linhas originais no pedido.

### [MEDIUM] Functional Bug: Faturamento inclui pedidos cancelados
File: models.py:239-245, models.py:256-272

Description: `relatorio_vendas` soma o total de todos os pedidos, inclusive os `cancelado`, embora o mesmo relatório conte os cancelados à parte. O valor alimenta `faturamento_bruto`, o desconto, `faturamento_liquido` e `ticket_medio`.

Impact: Um pedido de R$ 5.999,99 cancelado continua aparecendo como receita e ainda pode mudar a faixa de desconto exibida ao gestor.

Recommendation: Excluir os cancelados da soma e do divisor do ticket médio, mantendo `total_pedidos` e as contagens por status.

### [MEDIUM] Functional Bug: Status de pedido inexistente responde sucesso
File: controllers.py:245-252, models.py:279-283

Description: `atualizar_status_pedido` não confere se o `UPDATE` alterou alguma linha. As rotas de alterar e excluir produto respondem 404 nessa mesma situação.

Impact: `PUT /pedidos/999/status` responde "Status atualizado" e imprime a notificação de aprovação de um pedido que não existe. Um número digitado errado passa despercebido.

Recommendation: Verificar a quantidade de linhas alteradas, responder 404 e só notificar quando a mudança ocorrer.

### [MEDIUM] Functional Bug: Excluir produto apaga o nome dele nos pedidos antigos
File: models.py:68, models.py:192-196, models.py:224-228

Description: `deletar_produto` remove a linha mesmo quando há itens de pedido apontando para ela, e o histórico passa a mostrar "Desconhecido". O preço é copiado para o item, o que mostra a intenção de preservar o histórico. A coluna `ativo` (`database.py:22`) existe, mas não é usada para isso.

Impact: O cliente e o atendimento deixam de saber o que foi comprado em pedidos já feitos.

Recommendation: Fazer a exclusão marcar `ativo = 0` e filtrar os inativos na listagem, busca, consulta e compra. A API continua respondendo 404 para o produto excluído, e o histórico mantém o nome.

### [MEDIUM] Functional Bug: Carga inicial duplica usuários
File: database.py:56-57, database.py:75-84

Description: A carga verifica só se `produtos` está vazia, mas insere também os usuários. O README descreve esses dados como criados no primeiro boot. A severidade é MEDIUM porque exige excluir todos os produtos e reiniciar.

Impact: Nessa situação, a reinicialização cria outro administrador e outros dois clientes com os mesmos emails e com as senhas padrão, mesmo que as originais tenham sido alteradas.

Recommendation: Verificar cada tabela separadamente e executar a carga apenas em modo local.

### [MEDIUM] Functional Bug: Filtro de preço igual a zero é ignorado
File: models.py:294-297

Description: O controller converte `"0"` para `0.0`, mas `if preco_min:` e `if preco_max:` tratam zero como filtro ausente.

Impact: `GET /produtos/busca?preco_max=0` devolve o catálogo inteiro, em vez de só os produtos gratuitos.

Recommendation: Comparar com `None`, mantendo o parâmetro vazio como filtro ausente.

### [MEDIUM] Consultas N+1 em pedidos e contagens repetidas no relatório
File: models.py:187-193, models.py:219-225, models.py:139-141, models.py:154-166, models.py:239-254

Description: As listagens consultam os itens de cada pedido e depois o nome do produto de cada item. `criar_pedido` executa quatro comandos por item, e o relatório faz cinco consultas separadas na mesma tabela.

Impact: Listar N pedidos com M itens custa `1 + N + N×M` consultas. São 401 consultas para 100 pedidos de 3 itens.

Recommendation: Buscar itens e nomes com `JOIN` em uma consulta agrupada em memória, carregar os produtos do pedido com `IN` e calcular o relatório em uma única consulta agregada.

### [MEDIUM] Entradas sem validação de tipo viram erro 500
File: controllers.py:38-47, controllers.py:82-89, controllers.py:118-121, controllers.py:153-160, controllers.py:169-176, controllers.py:239-240, app.py:61-62

Description: Os campos são comparados, convertidos ou concatenados sem conferir o tipo. Login, status e `/admin/query` chamam `dados.get` sem verificar se o corpo é um objeto.

Impact: `"preco": "10"`, `"descricao": null`, senha numérica, `preco_min=abc` ou corpo `null` no login respondem 500. O cliente não sabe o que corrigir, e o monitoramento acusa falha do servidor.

Recommendation: Validar corpo, tipos e números na entrada, com funções compartilhadas e resposta 400.

### [MEDIUM] Serialização e validação duplicadas
File: models.py:12-21, models.py:31-40, models.py:304-313, models.py:79-86, models.py:95-102, models.py:178-199, models.py:211-231, controllers.py:28-46, controllers.py:72-90

Description: O dicionário de produto é montado em três lugares, e os de usuário e de pedido, em dois cada. A validação de produto tem duas cópias que já divergiram: só a criação confere o tamanho do nome e a categoria (`controllers.py:47-54`).

Impact: Um `PUT` aceita nome vazio e categoria `xyz`, que o `POST` recusa. Um campo novo no produto precisa ser incluído em três lugares.

Recommendation: Usar um serializador por entidade e um único validador de produto para criação e atualização.

### [MEDIUM] Tratamento de erro repetido que expõe a exceção
File: controllers.py:21-22, controllers.py:60-62, controllers.py:95-96, controllers.py:125-126, controllers.py:164-165, controllers.py:185-186, controllers.py:218-220, controllers.py:254-255, controllers.py:291-292, app.py:77-78

Description: Há 17 blocos `except Exception` que devolvem `str(e)` ao cliente (os demais aparecem com `grep -n "except Exception" app.py controllers.py`). Quatorze deles não registram o erro. Nos controllers, eles também capturam os erros HTTP do próprio Flask.

Impact: O cliente recebe mensagens internas do SQLite, úteis para explorar a injeção de SQL, enquanto a equipe fica sem registro da falha. Um JSON malformado responde 500 em vez de 400.

Recommendation: Registrar um tratador central de erros, com mensagem genérica para o cliente, detalhes só no log e preservação dos códigos HTTP do Flask.

### [MEDIUM] `print` no lugar de log
File: controllers.py:8, controllers.py:11, controllers.py:57, controllers.py:61, controllers.py:106, controllers.py:161, controllers.py:179, controllers.py:182, controllers.py:219, app.py:56

Description: O projeto usa 19 chamadas de `print` para registrar eventos e erros, sem nível nem horário. A busca `grep -n "print(" app.py controllers.py` mostra as demais. Três delas gravam o email do usuário por extenso.

Impact: Não dá para filtrar erros nem saber quando ocorreram. Os emails dos clientes ficam na saída do servidor.

Recommendation: Usar `logging` com nível configurável e registrar o identificador do usuário ou o email mascarado.

### [MEDIUM] Dependências com vulnerabilidades conhecidas
File: requirements.txt:1-2

Description: `flask-cors` 5.0.1 é afetado por [CVE-2024-6844](https://advisories.gitlab.com/pypi/flask-cors/CVE-2024-6844/), [CVE-2024-6839](https://nvd.nist.gov/vuln/detail/CVE-2024-6839) e [CVE-2024-6866](https://security-tracker.debian.org/tracker/CVE-2024-6866), corrigidos na 6.0.0. O Flask 3.1.1 é afetado por [CVE-2026-27205](https://nvd.nist.gov/vuln/detail/CVE-2026-27205), corrigido na 3.1.3. Não encontrei chamadas a APIs obsoletas no código.

Impact: As falhas do `flask-cors` envolvem regras de CORS por caminho, e a do Flask, o uso de `session`. O projeto não usa nenhum dos dois hoje, por isso a severidade é MEDIUM. Quem adicionar um desses recursos herda a falha.

Recommendation: Atualizar para `flask` 3.1.3 e `flask-cors` 6.0.0 ou superior e comparar as respostas após a troca.

### [LOW] Nomes que não comunicam
File: models.py:24, models.py:54, models.py:65, models.py:89, models.py:187, models.py:191, models.py:219, models.py:223, controllers.py:56, controllers.py:160

Description: O nome `id` encobre a função nativa do Python, e `cursor2` e `cursor3` não dizem o que consultam. São 14 ocorrências, e a busca `grep -nE "def \w+\(id\b|^ +id = |cursor[23] =" models.py controllers.py` mostra todas.

Impact: Nos laços aninhados de pedidos, o leitor precisa voltar ao SQL para saber o que cada cursor contém.

Recommendation: Usar `produto_id`, `usuario_id` e nomes que indiquem o conteúdo.

### [LOW] Números e textos mágicos nas regras
File: models.py:150, models.py:247, models.py:250, models.py:253, models.py:257-262, controllers.py:47-50, controllers.py:242, controllers.py:247, controllers.py:249

Description: As faixas de faturamento, os percentuais de desconto, os limites do nome e os status do pedido aparecem como literais dentro das regras.

Impact: Renomear um status exige encontrar cada texto. Se um for esquecido, a contagem do relatório zera sem erro.

Recommendation: Criar constantes nomeadas para status, limites e faixas de desconto junto às regras que as usam.

### [LOW] Código morto
File: models.py:2, database.py:2, models.py:63, models.py:70, models.py:122, models.py:283

Description: `sqlite3` em `models.py` e `os` em `database.py` são importados sem uso. Três funções devolvem `True` sem que ninguém leia o resultado, e o parâmetro `tipo` de `criar_usuario` nunca é informado.

Impact: O `return True` sugere uma confirmação que não existe, o que ajuda a esconder o caso do pedido inexistente.

Recommendation: Remover os imports e o parâmetro e trocar os `True` fixos por um resultado real, como a quantidade de linhas alteradas.

```
================================
Total: 29 findings
================================
```
