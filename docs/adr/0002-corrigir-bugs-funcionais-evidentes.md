# Corrigir também os Bugs Funcionais evidentes no código

Uma refatoração normalmente preserva o comportamento, inclusive o errado. Aqui, porém, o [enunciado](../DESAFIO.md) espera que os problemas encontrados sejam eliminados, e alguns deles são defeitos de negócio, como vender além do estoque. Decidimos corrigir todo Bug Funcional cujo comportamento esperado esteja evidente no próprio código e reservar a Pendência ao que não tem correção segura.

## Opções consideradas

- **Preservar os bugs e listá-los como Pendência:** é a refatoração mais conservadora, mas entrega um projeto com defeitos conhecidos.
- **Corrigir tudo o que parecer errado:** obriga a inventar regras de negócio que o código não comprova.

## Consequências

- Algumas respostas mudam de propósito. Um pedido que antes deixava o estoque negativo, por exemplo, passa a ser recusado.
- Uma mensagem que orienta a equipe, como "Devolver estoque", não prova que o sistema deveria fazer isso sozinho. Automatizá-la seria criar uma regra nova.
- Toda Pendência precisa de justificativa, e a meta é não ter nenhuma.
