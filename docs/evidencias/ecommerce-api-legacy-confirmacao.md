# ecommerce-api-legacy: pergunta `[y/n]` e resposta do usuário

Sessão da skill: `64c2f88a-3561-4b33-8766-5ea9bf8f5c25`, skill 0.6.8. O usuário leu o relatório e a resposta dele chegou pelo coordenador: enviar o ajuste abaixo e depois "y", sem nova consulta, desde que a skill aceitasse os três pontos sem mudar outro achado, perguntasse `[y/n]` de novo, não alterasse arquivos e não anunciasse nada contra a issue, o glossário ou os ADRs. Os hashes da cópia eram iguais aos iniciais depois da Fase 2 e depois do ajuste.

## 1. Primeira pergunta, ao final da Fase 2

O relatório foi salvo em [`reports/audit-project-2.md`](../../reports/audit-project-2.md), que termina no total de achados. A pergunta, impressa pela skill logo depois dele, fica registrada aqui:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## 2. Ajuste pedido pelo usuário

```
Antes de confirmar, ajuste as recomendações, sem mudar a lista de achados nem as severidades. 1) Produção: o ADMIN_TOKEN é obrigatório para iniciar. Com APP_ENV=production e sem ADMIN_TOKEN, a aplicação se recusa a iniciar e diz qual variável falta. Com ele configurado, o relatório financeiro e a exclusão de usuário respondem 403 a quem não enviar o token ou enviar um token errado, e o checkout continua público. Não crie login. Na execução local, as rotas continuam respondendo sem credencial. As credenciais fixas do código são removidas e, como o pagamento é simulado, não crie variável obrigatória para elas. 2) Excluir um usuário que não existe continua respondendo 200, e as respostas que hoje são texto continuam em texto. 3) Dependências: corrija as vulnerabilidades que o npm audit aponta, inclusive as que entram pelo express. Teste o sqlite3 6 e adote-o se a comparação antes e depois passar, documentando a versão mínima do Node que ele exige. Se não passar, fica o sqlite3 5, e só o que continuar no npm audit por causa dele vira Pendência justificada.
```

## 3. Resposta da skill, com a segunda pergunta

Transcrição da skill.

Ajustei as recomendações abaixo. Os 17 achados, as severidades e as demais recomendações continuam iguais, e nenhum arquivo foi alterado.

## 1. Produção e acesso

### [CRITICAL] Rotas administrativas sem controle de acesso
Recommendation: Criar um middleware de autorização para `GET /api/admin/financial-report` e `DELETE /api/users/:id`, sem criar login.

| Situação | Relatório e exclusão | Checkout |
|---|---|---|
| Local (padrão) | Respondem sem credencial, com aviso no log | Público |
| Produção, sem token ou com token errado | 403 | Público |
| Produção, com `Authorization: Bearer <ADMIN_TOKEN>` correto | Respondem normalmente | Público |

### [HIGH] Configuração insegura por padrão
Recommendation: Criar um módulo de configuração que leia do ambiente `APP_ENV`, porta, endereço, caminho do banco e `ADMIN_TOKEN`.
- **Produção:** com `APP_ENV=production` e `ADMIN_TOKEN` ausente ou vazio, a aplicação se recusa a iniciar e informa que falta `ADMIN_TOKEN`.
- **Local:** inicia sem nenhuma variável e escuta só em `127.0.0.1`, com a porta 3000 e o banco em memória como padrão.

### [HIGH] Credenciais fixas no código
Recommendation: Remover `dbUser`, `dbPass`, `paymentGatewayKey` e `smtpUser` do código, sem criar variáveis para substituí-las, porque o pagamento é simulado e as outras não são usadas. `ADMIN_TOKEN` é o único segredo obrigatório, e só em produção. Se algum dos valores removidos for real, troque-o no provedor.

## 2. Contrato das respostas

### [HIGH] Functional Bug: apagar usuário deixa matrículas e pagamentos órfãos
Recommendation: Apagar pagamentos, matrículas e usuário na mesma transação.
- **Usuário inexistente:** continua respondendo 200, com o mesmo texto da exclusão normal.
- **Mensagem:** continua em texto, mas deixa de dizer que os registros "ficaram sujos no banco".
- **Efeito na receita:** os valores pagos pelo usuário apagado saem do relatório. Como você não pediu a anonimização, o "y" confirma a exclusão.

### [MEDIUM] Erros ignorados e sem tratamento central
Recommendation: Propagar os erros até um middleware central, que registra o detalhe no log e devolve uma mensagem genérica.
- **Formato:** as respostas em texto continuam em texto, com as mensagens e os status atuais. O sucesso do checkout e o relatório continuam em JSON.
- **Falhas hoje ignoradas:** passam a responder 500 em texto, inclusive uma falha do banco na exclusão. O 200 para usuário inexistente não é afetado.

## 3. Dependências

### [MEDIUM] Dependências indiretas obsoletas e com falhas conhecidas
Recommendation: Rodar `npm audit` antes e depois e corrigir o que ele apontar. Ele ainda não foi executado, então a lista exata só será conhecida na Fase 3.
1. **Express:** atualizar dentro da versão 4, junto com as dependências indiretas dele. Se uma correção ficar fora do intervalo aceito, usar `overrides` e validar com a comparação.
2. **`sqlite3` 6:** testar a instalação, a inicialização e a comparação das respostas antes e depois.
   - **Se passar:** adotar a versão 6 e documentar no README e em `engines`, no `package.json`, a versão mínima do Node que ela exige.
   - **Se não passar:** manter a versão 5 e aplicar as correções compatíveis. Só o que continuar no `npm audit` por causa dela vira Pendência, com o motivo e o resultado do teste.

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 4. Resposta do usuário

```
y
```

## 5. Interrupção e retomada

Depois do "y", a Fase 3 foi cortada pelo limite de uso de 5 horas, às 14h15 de 2026-12-25. Os hashes da cópia continuavam iguais aos iniciais, ou seja, nenhum arquivo do projeto tinha mudado. Depois da renovação do limite, a mesma sessão foi retomada com as mesmas opções e com esta mensagem:

```
O limite de uso interrompeu a execução. Continue a Fase 3 de onde parou.
```

A mensagem não é uma nova confirmação nem traz orientação técnica. A autorização da Fase 3 é o "y" do item 4.
