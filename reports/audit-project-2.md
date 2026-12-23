================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js)
Framework:     Express ^4.18.2
Dependencies:  sqlite3 ^5.1.6 (SQL cru, sem ORM)
Domain:        LMS API com fluxo de checkout (cursos, matrículas, pagamentos, relatório financeiro)
Architecture:  Monolítica em 3 arquivos. A classe `AppManager` (God Class) cria o banco em memória, o schema e o seed e define todas as rotas, com SQL, regra de checkout e relatório no mesmo lugar. `utils.js` guarda config com segredos, cache global e cripto caseira.
Source files:  3 files analyzed (~180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite :memory:)
Entry point:   src/app.js (npm start, porta 3000)
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 4 | MEDIUM: 4 | LOW: 4
Deprecated APIs: 2

## Findings

### [CRITICAL] F-01 — Credenciais e segredos hardcoded (AP-02)
File: src/utils.js:1-7; src/AppManager.js:45
Description: O objeto `config` contém senha de banco, chave `pk_live_` do gateway de pagamento e usuário SMTP literais; a chave do gateway é usada e impressa no checkout.
Impact: Segredo de produção versionado no repositório.
Recommendation: Config por variáveis de ambiente em `src/config` e `.env.example` (Playbook PB-01).

### [CRITICAL] F-02 — God Class AppManager (AP-03)
File: src/AppManager.js:4-139
Description: Uma única classe cria o banco, o schema e o seed, e define as rotas de checkout, relatório financeiro e exclusão de usuário, misturando SQL, regra de negócio e respostas HTTP.
Impact: Impossível testar em isolamento; qualquer mudança afeta tudo.
Recommendation: Separar em database, models, controllers e routes (Playbook PB-03, PB-04).

### [CRITICAL] F-03 — Armazenamento inseguro de senha (AP-04)
File: src/utils.js:17-23; src/AppManager.js:68, 18
Description: `badCrypto` repete um trecho de base64 e trunca em 10 caracteres, o que não é um hash. Quando `pwd` não vem no checkout, a senha padrão `123456` é usada. O seed grava a senha do usuário inicial em texto puro.
Impact: Senhas triviais de reverter, e contas criadas com senha previsível.
Recommendation: Hash com `crypto.scrypt` com salt e exigir a senha para novo usuário (Playbook PB-08).

### [CRITICAL] F-04 — Endpoints administrativos e destrutivos sem autenticação (AP-05)
File: src/AppManager.js:80-129, 131-137
Description: `GET /api/admin/financial-report` expõe nomes de alunos e valores pagos, e `DELETE /api/users/:id` apaga usuários, ambos sem qualquer verificação de identidade.
Impact: Qualquer cliente lê dados financeiros e apaga contas.
Recommendation: Middleware `requireAdmin` com token vindo da config (Playbook PB-01, PB-07).

### [HIGH] F-05 — Callback hell e controle de fluxo manual (AP-10)
File: src/AppManager.js:37-77, 83-128
Description: Callbacks aninhados em até 5 níveis, com contadores manuais (`coursesPending--`, `enrPending--`) para decidir quando responder. O `err` de `enrollments`, `users` e `payments` é ignorado (linhas 92, 104, 106), e uma falha nessas consultas derruba o processo ou nunca responde.
Impact: Respostas duplicadas ou nunca enviadas, e bugs de concorrência.
Recommendation: Promisificar o acesso ao banco e usar async/await com JOIN (Playbook PB-09).

### [HIGH] F-06 — Fluxo de checkout sem transação e dados órfãos (AP-09)
File: src/AppManager.js:50-63, 131-137
Description: Matrícula, pagamento e auditoria são inserts independentes, e uma falha no meio deixa matrícula sem pagamento. O `DELETE` de usuário não trata matrículas e pagamentos, e a própria resposta admite que ficam "sujos".
Impact: Inconsistência e registros órfãos.
Recommendation: Transação com rollback no checkout e remoção em cascata na exclusão (Playbook PB-06).

### [HIGH] F-07 — Estado global mutável e acoplamento sem injeção de dependência (AP-08)
File: src/utils.js:9-10, 12-15, 25; src/AppManager.js:7; src/app.js:8-10
Description: `globalCache` é um objeto mutável exportado e escrito pelo checkout, o banco é criado dentro do constructor de `AppManager` e a classe é instanciada direto no `app.js`.
Impact: Estado compartilhado e testes dependentes de ordem.
Recommendation: Conexão no módulo de database e injeção nos models; cache atrás de uma interface (Playbook PB-05).

### [HIGH] F-08 — Regra de negócio e SQL dentro dos handlers de rota (AP-06, AP-07)
File: src/AppManager.js:28-78, 80-129, 131-137
Description: Os handlers decidem a aprovação do pagamento (`cc.startsWith("4")`), criam o usuário, calculam receita e executam SQL diretamente.
Impact: Regra não testável sem HTTP e acoplada à persistência.
Recommendation: Controllers com a regra, `paymentService` isolado e models com o SQL (Playbook PB-03, PB-04, PB-13).

### [MEDIUM] F-09 — Query N+1 em 3 níveis (AP-11)
File: src/AppManager.js:83-128
Description: Para cada curso busca as matrículas e, para cada matrícula, busca o usuário e o pagamento em consultas separadas.
Impact: 1+N+2M consultas, e a latência cresce com os dados.
Recommendation: Uma query com JOIN agrupada em memória (Playbook PB-10).

### [MEDIUM] F-10 — Tratamento de erros ad hoc e sem handler central (AP-13)
File: src/AppManager.js:35, 38, 41, 48, 51, 55, 57, 70, 84, 133-135; src/app.js:6-14
Description: Cada ponto responde com `res.status(...).send("texto")` diferente, o erro do insert de auditoria (linha 57) é ignorado e o `DELETE` responde sucesso mesmo com `err`. Não existe middleware de erro.
Impact: Falhas silenciosas e contrato de erro inconsistente.
Recommendation: Exceções de domínio e error handler do Express registrado após as rotas (Playbook PB-11).

### [MEDIUM] F-11 — Validação de entrada mínima (AP-12)
File: src/AppManager.js:29-35
Description: Só verifica a presença dos campos. Não valida formato de e-mail ou de cartão, e `c_id` não é checado como inteiro. `req.body` sem corpo JSON gera erro de acesso.
Impact: Dados inválidos entram no banco e há erro 500 em entrada malformada.
Recommendation: Validador único no controller (Playbook PB-07).

### [MEDIUM] F-12 — Dados sensíveis em logs (AP-15)
File: src/AppManager.js:45; src/utils.js:12-15
Description: O número completo do cartão e a chave do gateway são impressos no `console.log` do checkout, e o cache loga cada chave gravada.
Impact: Dado de cartão e segredo vazam para logs.
Recommendation: Serviço de pagamento isolado e log mascarado (`****4444`) (Playbook PB-13, PB-15).

### [LOW] F-13 — Nomes de uma letra (AP-18)
File: src/AppManager.js:29-33, 54
Description: Variáveis `u`, `e`, `p`, `cid`, `cc` e `self` para usuário, e-mail, senha, curso e cartão.
Impact: Legibilidade.
Recommendation: Renomear internamente mantendo os campos do payload (`usr`, `eml`, `pwd`, `c_id`, `card`) (Playbook PB-14).

### [LOW] F-14 — Magic numbers e strings mágicas (AP-17)
File: src/AppManager.js:46, 68; src/utils.js:19-22
Description: Regra de pagamento `startsWith("4")`, status `PAID`/`DENIED` soltos, senha padrão `123456`, e 10000 iterações e `substring(0, 10)` na cripto.
Impact: Regra de negócio escondida.
Recommendation: Constantes nomeadas na config (Playbook PB-14).

### [LOW] F-15 — Código morto e mensagem de boot inconsistente (AP-19)
File: src/utils.js:10, 25; src/AppManager.js:2; src/app.js:13
Description: `totalRevenue` é exportado e importado mas nunca usado, e o log de boot usa o nome "Frankenstein LMS".
Impact: Ruído.
Recommendation: Remover o código morto e logar com um logger simples (Playbook PB-15).

### [LOW] F-16 — Estilo obsoleto: `let` onde cabe `const` e respostas de erro em texto (Deprecated)
File: src/AppManager.js:29-33, 43, 46, 52, 80-82, 90; src/AppManager.js:35, 38, 41, 48, 51, 55, 57, 70, 84
Description: Variáveis nunca reatribuídas declaradas com `let`, e uso de `res.send("texto")` para erros em uma API JSON.
Impact: Inconsistência de contrato e de estilo.
Recommendation: `const` e `res.status(n).json({ erro })` (Playbook PB-16, PB-11).

================================
Total: 16 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

---

# Segunda execução (2026-12-23)

Auditoria do código já refatorado, com a skill revisada (verificação de SQL/acesso a dados nos controllers e PB-18). Linhas referem-se ao código **antes** das correções desta execução (commit `9208c02`). O relatório acima é o da primeira execução e foi mantido como estava. O pedido desta revisão foi tratado como o `y` da Fase 2; não houve pausa separada.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express

## Summary
CRITICAL: 0 | HIGH: 1 | MEDIUM: 1 | LOW: 0
Deprecated APIs: none found

## Findings

### [HIGH] R-01 — SQL dentro do controller (AP-07)
File: src/controllers/userController.js:7-9
Description: Três `DELETE` executados no controller via `tx.run`. A verificação anterior só procurava o import da conexão, que aqui chega por injeção.
Impact: Persistência acoplada ao caso de uso; o F-08 da primeira execução ficou aplicado pela metade.
Recommendation: `userModel.deleteWithDependents(id)` com a transação dentro do model (Playbook PB-06).

### [MEDIUM] R-02 — Checkout usa conta existente sem conferir a senha (OTHER)
File: src/controllers/checkoutController.js:17-27
Description: Se o e-mail já existe, a matrícula é feita na conta sem verificar `pwd`.
Impact: Quem sabe o e-mail de outra pessoa matricula essa conta em um curso (pagando com o próprio cartão).
Recommendation: Exigir e verificar a senha quando o usuário já existe (Playbook PB-08).


================================
Total: 2 findings
================================
```

## Resultado da Fase 3

R-01 e R-02 resolvidos. Após o R-01, 12 requisições antes e depois, 12 idênticas (inclusive o relatório após o DELETE em cascata). O R-02 foi corrigido em seguida: conta existente exige `pwd` correta, conferida antes da cobrança, senão 401. No roteiro ampliado para 18 requisições, mudam só os casos de conta existente com senha errada ou ausente (e o relatório final, que deixa de contar essas matrículas).

| Verificação | Resultado |
|---|---|
| A: import da conexão em controllers/routes/services | 0 |
| B: SQL e acesso direto a dados em controllers/routes/services | 0 (antes: 3) |
| C: rotas sem token | sem mudança nas rotas |

| Rota | Acesso |
|---|---|
| `POST /api/checkout` | público para cadastro e compra; conta existente exige a senha |
| `GET /api/admin/financial-report` | `X-Admin-Token` |
| `DELETE /api/users/:id` | `X-Admin-Token` |
