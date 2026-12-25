# task-manager-api: checklist de validação

Skill `refactor-arch` 0.6.8, 2026-12-25. Caminhos relativos a `task-manager-api/`.

## Fase 1 — Análise
- [x] Linguagem detectada corretamente: Python ([saída](task-manager-api-fase1.md))
- [x] Framework detectado corretamente: Flask 3.0.0
- [x] Domínio da aplicação descrito corretamente: API de gestão de tarefas de equipe (Task Manager)
- [x] Número de arquivos analisados condiz com a realidade: 15 arquivos `.py`

## Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência ([relatório](../../reports/audit-project-3.md))
- [x] Cada finding tem arquivo e linhas exatos: conferidos no código original. O texto do relatório tem erros de conteúdo, entre eles a contagem de rotas sensíveis e a fórmula de consultas de `GET /tasks`, listados no [diário](../diario-da-skill.md#erros-encontrados-no-relatório)
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados: 22 (4 CRITICAL, 5 HIGH, 10 MEDIUM, 3 LOW)
- [x] Detecção de APIs deprecated incluída (se aplicável): `datetime.utcnow()` e `Query.get()`
- [x] Skill pausa e pede confirmação antes da Fase 3 ([confirmação](task-manager-api-confirmacao.md)); cópia sem alterações antes do "y"

## Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC: `models/`, `controllers/`, `routes/`, `views/`
- [x] Configuração extraída para módulo de config (sem hardcoded): `config/settings.py`. As senhas de demonstração ficam em `seed.py`, que recusa rodar em produção
- [x] Models criados para abstrair dados: `models/`
- [x] Views/Routes separadas para visualização ou roteamento: `routes/` e `views/`
- [x] Controllers concentram o fluxo da aplicação: `controllers/`
- [x] Error handling centralizado: `middlewares/error_handler.py`
- [x] Entry point claro: `app.py` (`create_app` e `main`)
- [x] Aplicação inicia sem erros: `python app.py`, sem `.env`, com e sem o seed ([logs](task-manager-api-logs.md))
- [x] Endpoints originais respondem corretamente: 22 de 22 com entrada válida, iguais aos do original em status e corpo JSON, fora o hash de senha, o token e os horários de criação. `tasks_completed_last_7_days` muda de propósito: conta pela data de conclusão, e não pela última edição

## Falha não corrigida, aceita pelo usuário

- [ ] **Entrada que causa erro 500 responde 400: parcial.** Um corpo com `name: NaN` responde 500 em `POST /users`, `PUT /users/<id>`, `POST /categories` e `PUT /categories/<id>`, como no original. A skill deu o achado de validação como corrigido. O usuário aceitou a falha em 2026-12-25. Alcance no [diário](../diario-da-skill.md#projeto-3-task-manager-api-2026-12-25).
