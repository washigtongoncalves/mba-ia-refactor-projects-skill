# code-smells-project: pergunta `[y/n]` e resposta do usuário

Sessão da skill: `c7e8cc42-94d1-42c9-8788-3e9d7aaf1e9e`, skill 0.6.8. A resposta do usuário chegou pelo coordenador: ajustar três pontos e depois "y". Os hashes da cópia eram iguais aos iniciais depois da Fase 2 e depois do ajuste.

## 1. Primeira pergunta, ao final da Fase 2

O relatório foi salvo em [`reports/audit-project-1.md`](../../reports/audit-project-1.md), que termina no total de achados. A pergunta, impressa pela skill logo depois dele, fica registrada aqui:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## 2. Três ajustes pedidos pelo usuário

```
Antes de confirmar, três ajustes. 1) Senhas: não converta na inicialização. Cada senha antiga em texto puro deve continuar funcionando e ser convertida para hash forte no próximo login bem-sucedido do usuário. 2) /admin/query: em produção deve responder com o ADMIN_TOKEN, sem variável extra para habilitar, e recusar com 403 sem ele. 3) Em produção, o usuário comum continua acessando o próprio cadastro em GET /usuarios/<id>. O resto do relatório está aprovado como está.
```

## 3. Resposta da skill, com a segunda pergunta

Transcrição da skill. Na Fase 3, ela mesma corrigiu a consequência em que dizia que o `ADMIN_TOKEN` permitiria alterar dados ([saída](code-smells-project-fase3.md)).

Os três ajustes mudam só o campo Recommendation de três findings. Os outros 26, as severidades e o total de 29 continuam iguais, e nenhum arquivo foi alterado.

### [CRITICAL] Senhas armazenadas e comparadas em texto puro
Recommendation: Gravar as senhas novas com hash forte de `werkzeug.security` e verificar a senha fora do SQL. A inicialização não converte nada: cada senha antiga em texto puro continua funcionando e é trocada pelo hash no próximo login bem-sucedido do usuário. Um login com senha errada não altera o registro.

**Consequência:** a senha de quem nunca mais fizer login continua em texto puro no `loja.db`. Por isso, na auditoria final, vou considerar o finding corrigido no código e informar essa pendência nos dados.

### [CRITICAL] Rotas administrativas abertas executam SQL arbitrário e apagam o banco
Recommendation: Em produção, `/admin/query` funciona com o `ADMIN_TOKEN` lido do ambiente, sem variável extra para habilitar, e responde 403 se ele faltar ou estiver errado. O token de login de um usuário `admin` não serve nessa rota. Se o `ADMIN_TOKEN` não estiver configurado, ela sempre responde 403. `/admin/reset-db` continua como estava no relatório, exigindo credencial de administrador em produção.

**Consequência:** quem tiver o `ADMIN_TOKEN` poderá ler e alterar qualquer dado em produção, inclusive as senhas ainda não convertidas. Ele precisa ser longo, aleatório e guardado como segredo.

### [CRITICAL] Operações sensíveis sem autenticação nem autorização
Recommendation: Fazer o login devolver também um token assinado com expiração e criar middlewares de autenticação e de administrador, aplicados em produção:

| Acesso em produção | Rotas |
|---|---|
| Público | consulta de produtos, cadastro de usuário, login, `/` e `/health` |
| Próprio usuário ou administrador | `GET /usuarios/<id>`, `POST /pedidos`, `GET /pedidos/usuario/<id>` |
| Administrador | criar, alterar e excluir produtos, `GET /usuarios`, `GET /pedidos`, mudança de status e relatório de vendas |

Em `GET /usuarios/<id>`, o usuário comum vê apenas o próprio cadastro, sem o campo `senha`, e recebe 403 ao pedir o de outra pessoa.

Em modo local, as rotas continuam acessíveis sem credencial, como o relatório já previa.

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

## 4. Resposta do usuário

```
y
```
