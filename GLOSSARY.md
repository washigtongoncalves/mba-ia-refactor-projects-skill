# Refatoração Arquitetural Automatizada

Contexto do desafio `refactor-arch`: uma skill que analisa, audita e refatora projetos legados para MVC sem quebrar quem já os utiliza.

## Linguagem

### Contrato e acesso

**Contrato Observável**:
O que um cliente percebe de um endpoint na Execução Local: rota, método, status e formato da resposta. A refatoração o preserva, exceto por dados sensíveis na resposta, entrada inválida, SQL arbitrário que altera dados, efeitos da correção de SQL Injection e de Bugs Funcionais, credencial exigida em rota esquecida aberta por um projeto que já protege as demais, e, no login, o acréscimo de um token ou a substituição de um token falso por um assinado.
_Evitar_: comportamento original, compatibilidade

**Execução Local**:
Modo padrão da aplicação, em que a refatoração não passa a exigir credencial, salvo em rota esquecida aberta por um projeto que já protege as demais, e só a própria máquina alcança os endpoints.
_Evitar_: modo dev, modo debug

**Produção**:
Modo em que as Rotas Sensíveis exigem credencial e a falta de um segredo impede a inicialização.
_Evitar_: modo seguro, prod

**Nível de Acesso**:
Classificação de cada endpoint quanto a quem pode chamá-lo em Produção. É Público quando antecede a credencial, informa o estado do serviço, expõe a visitantes um catálogo sem dado pessoal, como o de uma loja, ou é a compra ou solicitação que o visitante faz sem ter conta; Autenticado quando trata dados do próprio usuário ou recurso de trabalho que a equipe compartilha, como tarefas e seus relatórios, inclusive na exclusão de tarefas, ou os clientes que ela atende, quando todas as contas são da equipe, ou quando consulta categorias de uso interno; Administrador quando reúne dados cadastrais ou financeiros de vários usuários, quando gerencia usuários, permissões, catálogo e categorias, ou quando decide o andamento de uma operação, como aprovar um pedido.
_Evitar_: permissão, role

**Rota Sensível**:
Endpoint de nível Autenticado ou Administrador, ou seja, todo aquele que não é Público.
_Evitar_: rota protegida, rota privada

**Rota Administrativa Destrutiva**:
Rota Sensível que dá a quem a chama poder irrestrito sobre os dados, como apagar o banco ou executar SQL arbitrário.
_Evitar_: rota admin, endpoint de debug

### Achados

**Anti-pattern**:
Defeito em como o código recebe, organiza ou protege os dados, incluindo validação de entrada ausente.
_Evitar_: code smell, problema

**Bug Funcional**:
Defeito no que o negócio faz com os dados, como vender além do estoque ou deixar matrículas órfãs. É corrigido quando o próprio código evidencia o comportamento esperado; uma mensagem que orienta a equipe não é essa evidência.
_Evitar_: erro, falha

**Pendência**:
Achado que a refatoração não corrige por não haver correção segura, sempre com justificativa. É exceção: a meta é zero.
_Evitar_: dívida técnica, débito, TODO
