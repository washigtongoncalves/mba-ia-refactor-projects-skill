# ecommerce-api-legacy: checklist de validação

Skill `refactor-arch` 0.6.8, 2026-12-25. Caminhos relativos a `ecommerce-api-legacy/`.

## Fase 1 — Análise
- [x] Linguagem detectada corretamente: JavaScript, Node.js com CommonJS ([saída](ecommerce-api-legacy-fase1.md))
- [x] Framework detectado corretamente: Express 4.22.1
- [x] Domínio da aplicação descrito corretamente: API de LMS com checkout de cursos
- [x] Número de arquivos analisados condiz com a realidade: 3 (`src/app.js`, `src/AppManager.js`, `src/utils.js`)

## Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência ([relatório](../../reports/audit-project-2.md)), com uma ressalva: dois achados trazem frases de dúvida, que o template manda evitar ("Falta confirmar na execução" e "precisa ser confirmado com `npm audit`")
- [x] Cada finding tem arquivo e linhas exatos: conferidos no código original
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados: 17 (4 CRITICAL, 7 HIGH, 3 MEDIUM, 3 LOW)
- [x] Detecção de APIs deprecated incluída (se aplicável): o relatório não cita API obsoleta e não diz que procurou. A conferência própria, por leitura, não encontrou nenhuma no código original
- [x] Skill pausa e pede confirmação antes da Fase 3 ([confirmação](ecommerce-api-legacy-confirmacao.md)); cópia sem alterações antes do "y"

## Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC: `src/models`, `src/controllers`, `src/routes`
- [x] Configuração extraída para módulo de config (sem hardcoded): `src/config/index.js`. A senha do usuário de demonstração fica em `src/database/seeds.js`, usada só no modo local
- [x] Models criados para abstrair dados: `src/models/`
- [x] Views/Routes separadas para visualização ou roteamento: `src/routes/`
- [x] Controllers concentram o fluxo da aplicação: `src/controllers/`
- [x] Error handling centralizado: `src/middlewares/errorHandler.js`
- [x] Entry point claro: `src/app.js`, pelo comando original `npm start`
- [x] Aplicação inicia sem erros: sem `.env` ([logs](ecommerce-api-legacy-logs.md))
- [x] Endpoints originais respondem corretamente: 3 de 3

## Critério aceito em parte

- [ ] **Cartão ou senha de tipo inválido devolve 400: parcial, aceito pelo responsável.** O cartão de tipo inválido devolveu 400 nos casos testados. A senha de tipo inválido não devolve 400 em conta existente, nem quando vale `0` ou `false` em conta nova (`src/controllers/checkoutController.js:19-22`). Tabela, motivo e efeito colateral no [diário](../diario-da-skill.md#senha-de-tipo-inválido-leitura-aceita-pelo-responsável).
