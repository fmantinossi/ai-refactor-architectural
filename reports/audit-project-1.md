================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.9
Framework:     Flask 3.1.1
Dependencies:  flask-cors 5.0.1 (sqlite3 da stdlib, SQL cru, sem ORM)
Domain:        API de E-commerce (produtos, usuários/login, pedidos, relatório de vendas)
Architecture:  Camadas misturadas. Existem app.py, controllers.py, models.py e database.py, mas models.py concentra SQL, regra de negócio e formatação dos 4 domínios. Controllers acessam o banco e disparam notificações. app.py define rotas e 2 endpoints admin com SQL.
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite, loja.db)
Entry point:   app.py (python app.py, porta 5000)
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 4 | HIGH: 4 | MEDIUM: 5 | LOW: 3
Deprecated APIs: none found

## Findings

### [CRITICAL] F-01 — SQL Injection (AP-01)
File: models.py:28, 48-49, 58-60, 68, 92, 110, 127-128, 140, 150, 155, 163-166, 174, 188, 192, 220, 224, 280, 291-297; app.py:59-79
Description: Queries montadas por concatenação de strings com dados do cliente (login, CRUD de produtos/usuários, busca com LIKE). `/admin/query` executa o SQL recebido no body.
Impact: Bypass de login (`' OR '1'='1`), leitura, alteração ou destruição arbitrária de dados.
Recommendation: Queries parametrizadas (`?`) e remoção de `/admin/query` (Playbook PB-02).

### [CRITICAL] F-02 — Endpoints administrativos sem autenticação (AP-05)
File: app.py:47-79
Description: `/admin/reset-db` apaga todas as tabelas e `/admin/query` executa SQL arbitrário, ambos sem qualquer verificação de identidade.
Impact: Qualquer cliente apaga ou lê todo o banco.
Recommendation: Exigir token admin vindo da config e remover o endpoint de SQL arbitrário (Playbook PB-01, PB-07).

### [CRITICAL] F-03 — Credenciais e segredos hardcoded / vazados (AP-02)
File: app.py:7; controllers.py:285-289
Description: SECRET_KEY fixa no código; `/health` devolve `secret_key`, `db_path` e `debug` na resposta.
Impact: Segredo versionado e exposto pela API.
Recommendation: Config por variáveis de ambiente e health sem segredos (Playbook PB-01).

### [CRITICAL] F-04 — Armazenamento inseguro de senha (AP-04)
File: database.py:31, 76-78; models.py:83, 99, 110-111, 127-128
Description: Senhas em texto puro na coluna `senha`, comparadas na própria query de login e retornadas em `GET /usuarios` e `GET /usuarios/<id>`.
Impact: Credenciais recuperáveis e tomada de contas.
Recommendation: Hash com werkzeug, verificação em código e senha fora do payload (Playbook PB-08).

### [HIGH] F-05 — God File: models.py concentra todos os domínios (AP-03)
File: models.py:1-314
Description: Um único arquivo com acesso a dados, regra de negócio (desconto, estoque, total) e formatação para produtos, usuários, pedidos e relatórios.
Impact: Impossível testar isoladamente; qualquer mudança afeta tudo.
Recommendation: Separar em models por entidade e controllers com a regra (Playbook PB-03, PB-04).

### [HIGH] F-06 — Lógica de negócio e side effects no Controller/Model (AP-06, AP-15)
File: models.py:133-169, 256-262; controllers.py:208-210, 247-250
Description: Cálculo de total e baixa de estoque dentro do model, desconto por faixa no model e notificações (`print` de e-mail/SMS/push) dentro dos controllers.
Impact: Camadas misturadas e regra não testável sem banco/HTTP.
Recommendation: Regras no controller/service e notificação em serviço próprio (Playbook PB-04, PB-13).

### [HIGH] F-07 — Estado global mutável e acesso a dados no Controller (AP-08, AP-07)
File: database.py:4-10; controllers.py:3, 264-290; app.py:2-4, 47-79
Description: Conexão única global com `check_same_thread=False`; `health_check` e as rotas admin usam `get_db()` e SQL direto fora dos models.
Impact: Race conditions, acoplamento apresentação ↔ persistência.
Recommendation: Conexão por request e SQL só nos models (Playbook PB-05, PB-03).

### [HIGH] F-08 — Fluxo de pedido sem transação (AP-09)
File: models.py:133-169
Description: Pedido, itens e baixa de estoque são escritos em passos independentes com um commit no final; retornos de erro no meio não fazem rollback do que já foi executado.
Impact: Estado parcial e estoque inconsistente.
Recommendation: Transação com rollback em exceção (Playbook PB-06).

### [MEDIUM] F-09 — Query N+1 (AP-11)
File: models.py:171-201, 203-233
Description: Para cada pedido consulta itens e, para cada item, o produto (cursor2/cursor3 em loops).
Impact: 1+N+M consultas; latência cresce com os dados.
Recommendation: JOIN único agrupado em memória (Playbook PB-10).

### [MEDIUM] F-10 — Validação ausente, inconsistente e duplicada (AP-12)
File: controllers.py:24-62, 64-96, 169-171, 239-240, 118-121
Description: O PUT de produto não valida tamanho do nome nem categoria (o POST valida); `login` e `atualizar_status_pedido` quebram com body nulo; `float()` da busca sem tratamento; tipos não verificados.
Impact: Dado inválido entra pelo PUT e há 500 em entrada malformada.
Recommendation: Validadores únicos usados em POST e PUT (Playbook PB-07).

### [MEDIUM] F-11 — Tratamento de erros duplicado que vaza detalhes (AP-13)
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262; app.py:78-79
Description: `try/except Exception` em cada handler devolve `str(e)` ao cliente.
Impact: Vazamento de internals e repetição.
Recommendation: Handler central e exceções de domínio (Playbook PB-11).

### [MEDIUM] F-12 — Configuração de execução insegura (AP-16)
File: app.py:8-9, 88; controllers.py:286-288
Description: `DEBUG=True` fixo, `host="0.0.0.0"` com debug, CORS aberto e `"ambiente": "producao"` junto de `debug: True`.
Impact: Console de debug acessível remotamente.
Recommendation: Debug e host via config/env com defaults seguros (Playbook PB-01).

### [MEDIUM] F-13 — Código duplicado (AP-14)
File: models.py:12-21, 31-40, 304-313, 95-102 vs 79-86, 178-199 vs 211-232
Description: O dict de produto é montado 3 vezes, o de usuário 2 vezes, e `get_pedidos_usuario` e `get_todos_pedidos` são quase idênticas.
Impact: Correção precisa ser feita em vários lugares.
Recommendation: Funções de serialização e de consulta únicas (Playbook PB-12).

### [LOW] F-14 — Magic numbers e strings mágicas (AP-17)
File: models.py:257-262; controllers.py:43-50, 52, 242
Description: Faixas 10000/5000/1000 e taxas 0.1/0.05/0.02, limites de nome (2/200), lista de categorias e de status literais no código.
Impact: Regra de negócio escondida.
Recommendation: Constantes nomeadas na config (Playbook PB-14).

### [LOW] F-15 — print como logging e parâmetro que sombreia builtin (AP-19, AP-18)
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 219, 248, 250; app.py:56, 83-86; models.py:24, 54, 65, 89
Description: `print` usado como log e parâmetro/variável `id` que sombreia o builtin.
Impact: Sem níveis de log; legibilidade.
Recommendation: Módulo `logging` e nomes explícitos (Playbook PB-15, PB-14).

### [LOW] F-16 — Imports não usados e prints de boot (AP-19)
File: models.py:2; app.py:1
Description: `import sqlite3` em models.py nunca é usado; `request` importado em app.py só atende ao endpoint admin que será removido.
Impact: Ruído.
Recommendation: Remover imports mortos (Playbook PB-15).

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
Project: code-smells-project
Stack:   Python + Flask

## Summary
CRITICAL: 2 | HIGH: 0 | MEDIUM: 0 | LOW: 0
Deprecated APIs: none found

## Findings

### [CRITICAL] R-01 — Rotas de dados e de escrita sem autenticação (AP-05)
File: src/views/usuario_routes.py:9, 14; src/views/pedido_routes.py:9, 14, 19, 24; src/views/sistema_routes.py:20; src/views/produto_routes.py:24, 29, 34
Description: Só `/admin/reset-db` era protegido. Usuários, pedidos e relatório de vendas eram legíveis por qualquer um, e produtos e status de pedido podiam ser alterados sem identidade.
Impact: Vazamento de dados pessoais e de faturamento; catálogo e pedidos alteráveis.
Recommendation: Token assinado no login e autorização por rota, inclusive leituras (Playbook PB-18).

### [CRITICAL] R-02 — Default público para a chave de assinatura (AP-02)
File: src/config/settings.py:6
Description: `SECRET_KEY` cai em um valor literal versionado quando a variável não existe.
Impact: Com autenticação por token, quem lê o repositório assina um token de admin.
Recommendation: Sem `SECRET_KEY` no ambiente, gerar chave aleatória (Playbook PB-01).


================================
Total: 2 findings
================================
```

## Resultado da Fase 3

Os 2 findings foram resolvidos. 60 requisições antes e depois, sem nenhum 5xx; as diferenças vêm das rotas agora protegidas (e do estado do banco que deixou de ser alterado por anônimos) e do campo `token` no login.

| Verificação | Resultado |
|---|---|
| A: import da conexão em controllers/routes/services | 0 |
| B: SQL e acesso direto a dados em controllers/routes/services | 0 |
| C: rotas sem token | só `/`, `/health`, `/login`, `POST /usuarios`, `GET /produtos*`; `/admin/reset-db` responde 403 sem `ADMIN_TOKEN` |

| Rota | Acesso |
|---|---|
| `GET /`, `GET /health` | público (status, sem dados pessoais) |
| `POST /login`, `POST /usuarios` | público (entrada e cadastro) |
| `GET /produtos`, `/produtos/busca`, `/produtos/<id>` | público (catálogo da loja) |
| `POST /pedidos` | logado; cliente só cria pedido para si |
| `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` | dono ou admin |
| `GET /usuarios`, `GET /pedidos`, `GET /relatorios/vendas` | admin |
| `POST/PUT/DELETE /produtos`, `PUT /pedidos/<id>/status` | admin |
| `POST /admin/reset-db` | `X-Admin-Token` |
