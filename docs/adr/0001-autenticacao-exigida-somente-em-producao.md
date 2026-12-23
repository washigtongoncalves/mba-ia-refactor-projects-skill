# Autenticação implementada em três níveis, exigida somente em produção

Os três projetos deixam qualquer pessoa ler dados pessoais e apagar registros, mas o [enunciado](../DESAFIO.md) exige que os endpoints originais continuem respondendo após a refatoração. Decidimos classificar cada endpoint em um Nível de Acesso (Público, Autenticado ou Administrador), implementar a verificação e exigi-la somente em Produção. A Execução Local, que é o padrão, preserva o Contrato Observável.

**Exceção:** se o projeto já exige credencial nas outras Rotas Sensíveis e o código ou a documentação dele mostra que uma rota aberta também deveria exigir, a falta de proteção é um defeito com comportamento esperado evidente. A correção vale nos dois modos. Nenhum dos três projetos do desafio está nesse caso, porque nenhum exige credencial hoje.

## Opções consideradas

- **Exigir credencial sempre:** elimina a falha em qualquer ambiente, mas os clientes atuais passariam a receber 401 e 403.
- **Não implementar e registrar como Pendência:** preserva o contrato, mas deixa sem correção uma das falhas mais graves dos três projetos.

## Consequências

- Quem roda a aplicação sem configurar nada não está protegido por credencial. Por isso a Execução Local atende só a própria máquina e avisa no log que a autenticação está desligada.
- Em Produção, os clientes atuais precisam passar a enviar credencial nas Rotas Sensíveis.
- Na exceção acima, quem usava a rota esquecida sem credencial passa a ser recusado também na Execução Local. A skill informa essa diferença ao final.
- As duas formas de execução precisam ser testadas.
- Dados sensíveis saem das respostas nos dois modos, porque essa proteção não depende de credencial.
