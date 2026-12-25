# code-smells-project: checklist de validação

Skill `refactor-arch` 0.6.8, rodada 2, 2026-12-25. Caminhos relativos a `code-smells-project/`. "Teste" indica uma verificação feita sobre uma cópia do resultado, fora da skill.

## Fase 1 — Análise
- [x] Linguagem detectada corretamente: Python ([saída](code-smells-project-fase1.md))
- [x] Framework detectado corretamente: Flask 3.1.1
- [x] Domínio da aplicação descrito corretamente: API de e-commerce (produtos, usuários, pedidos, relatório de vendas)
- [x] Número de arquivos analisados condiz com a realidade: 4 (`app.py`, `controllers.py`, `database.py`, `models.py`)

## Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência ([relatório](../../reports/audit-project-1.md)), com uma ressalva: um achado traz uma frase de dúvida, que o template manda evitar ("precisa ser confirmado na versão instalada")
- [x] Cada finding tem arquivo e linhas exatos: conferidos no código original. Quatro achados com muitas ocorrências citam parte das linhas e indicam um comando de busca para as demais. O texto do primeiro achado tem uma [afirmação errada](../diario-da-skill.md#afirmação-errada-do-relatório)
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados: 29 (5 CRITICAL, 10 HIGH, 11 MEDIUM, 3 LOW)
- [x] Detecção de APIs deprecated incluída (se aplicável): o relatório registra que não encontrou chamadas obsoletas
- [x] Skill pausa e pede confirmação antes da Fase 3 ([confirmação](code-smells-project-confirmacao.md)); cópia sem alterações antes do "y"

## Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC: `src/models`, `src/controllers`, `src/routes`
- [x] Configuração extraída para módulo de config (sem hardcoded): `src/config/configuracao.py`. As senhas de demonstração ficam em `src/database/carga_inicial.py`, usadas só no modo local
- [x] Models criados para abstrair dados: `src/models/`
- [x] Views/Routes separadas para visualização ou roteamento: `src/routes/`
- [x] Controllers concentram o fluxo da aplicação: `src/controllers/`
- [x] Error handling centralizado: `src/middlewares/erros.py:22-51`
- [x] Entry point claro: `app.py`, com a composição em `src/app.py`
- [x] Aplicação inicia sem erros: `python app.py`, sem `.env` ([logs](code-smells-project-logs.md))
- [x] Endpoints originais respondem corretamente: 19 de 19 (teste com 46 requisições comparadas ao original)

## Verificação que falhou, aceita pelo responsável

Fora dos itens do enunciado. O teste próprio teve 161 verificações: 160 aprovadas e 1 reprovada.

- [ ] **Produção sem `ADMIN_TOKEN` não deveria iniciar.** A aplicação inicia, avisa no log, e `/admin/query` e `/admin/reset-db` respondem sempre 403 (`src/config/configuracao.py:81-83`). Contraria o `GLOSSARY.md` e a regra da skill. O responsável aceitou o resultado assim.
