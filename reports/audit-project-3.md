================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.9
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1 (SQLAlchemy 2.x), flask-cors 4.0.0 (marshmallow, requests e python-dotenv declarados mas não usados)
Domain:        API de Task Manager (tasks, usuários, categorias, relatórios e estatísticas)
Architecture:  Parcialmente em camadas. Existem models/ (SQLAlchemy), routes/ (3 Blueprints), services/ e utils/, mas não há camada de controllers: as rotas concentram regra de negócio e acesso a dados. services/ e utils/helpers.py quase não são usados. app.py cria o app no import, com config hardcoded.
Source files:  15 files analyzed (~1158 lines)
DB tables:     users, categories, tasks (SQLite, tasks.db)
Entry point:   app.py (python app.py, porta 5000; seed.py popula o banco)
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 3 | HIGH: 4 | MEDIUM: 8 | LOW: 3
Deprecated APIs: 2

## Findings

### [CRITICAL] F-01 — Armazenamento inseguro de senha e hash exposto na API (AP-04)
File: models/user.py:21, 29, 32; routes/user_routes.py:85, 129, 209
Description: A senha é gravada com MD5 sem salt (`hashlib.md5`), e `User.to_dict()` inclui o campo `password`. Esse dict é devolvido no POST /users, no PUT /users/<id>, no GET /users/<id> e no /login.
Impact: Hashes MD5 quebram em segundos, e a API entrega o hash de cada conta que consulta.
Recommendation: `generate_password_hash`/`check_password_hash` e remover `password` do `to_dict` (Playbook PB-08).

### [CRITICAL] F-02 — Credenciais e segredos hardcoded (AP-02)
File: app.py:13; services/notification_service.py:7-10
Description: `SECRET_KEY` literal no app e usuário/senha de SMTP literais na classe de notificação.
Impact: Segredos versionados no repositório.
Recommendation: Config por variáveis de ambiente em `config/settings.py` (Playbook PB-01).

### [CRITICAL] F-03 — Autenticação falsa e nenhuma rota protegida (AP-05)
File: routes/user_routes.py:185-211, 134-151; routes/task_routes.py:225-238; routes/report_routes.py:211-223
Description: O login devolve o token fixo `'fake-jwt-token-' + id` que nenhuma rota valida. Todas as rotas são públicas, inclusive DELETE de usuário (que apaga as tasks dele), de task e de categoria, e a troca de `role` no PUT /users.
Impact: Qualquer cliente apaga dados e se promove a admin.
Recommendation: Token assinado e decorator de autorização aplicado às rotas de escrita e de usuários (Playbook PB-07, PB-01).

### [HIGH] F-04 — Lógica de negócio duplicada dentro das rotas (AP-06)
File: routes/task_routes.py:30-39, 71-80, 284-287; routes/report_routes.py:33-43, 132-135; routes/user_routes.py:171-180; routes/report_routes.py:12-101, 103-155
Description: A regra de "task atrasada" está copiada em 6 pontos, e os cálculos de estatísticas e produtividade vivem dentro dos handlers. `Task.is_overdue()` existe em models/task.py:50-60 e nenhuma rota o usa.
Impact: Regra repetida, e uma correção precisa ser feita em 6 lugares.
Recommendation: Usar `Task.is_overdue()` e mover os cálculos para controllers/services (Playbook PB-04, PB-12).

### [HIGH] F-05 — Sem camada de controllers: acesso a dados e fluxo dentro das rotas (AP-07, AP-03)
File: routes/task_routes.py:11-299; routes/user_routes.py:10-211; routes/report_routes.py:12-223
Description: Cada handler faz `Model.query`, validação, commit/rollback e montagem da resposta. Os 3 arquivos misturam responsabilidades de view, controller e model, e `report_routes.py` também implementa o CRUD de categorias.
Impact: Não testável sem HTTP, e o roteamento fica acoplado à persistência.
Recommendation: Criar `controllers/` e deixar as rotas apenas mapeando URL para controller (Playbook PB-03, PB-04).

### [HIGH] F-06 — Camadas existentes ignoradas: services e utils sem uso (AP-06, AP-14)
File: utils/helpers.py:19-23, 57-116; services/notification_service.py:1-48; models/task.py:23-36
Description: `process_task_data`, `validate_email`, as constantes de `helpers.py` e todo o `NotificationService` nunca são importados. As rotas repetem a validação à mão, e `Task.to_dict()` é ignorado em `get_tasks` e `get_user_tasks`, que montam o dict campo a campo.
Impact: Código morto e validação divergente entre rotas.
Recommendation: Conectar o service e os validadores aos controllers e reutilizar `to_dict` (Playbook PB-07, PB-12, PB-13).

### [HIGH] F-07 — Sem composition root: app global, config hardcoded e create_all no import (AP-08)
File: app.py:9-31; seed.py:2
Description: O app é criado no escopo do módulo com a URI do banco e a chave literais, e `db.create_all()` roda no import. O `seed.py` importa `app` apenas para obter o contexto.
Impact: Estado global, difícil de testar e de configurar por ambiente.
Recommendation: `create_app()` com `config/settings.py`, extensões inicializadas na factory (Playbook PB-05, PB-17).

### [MEDIUM] F-08 — Query N+1 (AP-11)
File: routes/task_routes.py:41-57; routes/report_routes.py:55-56, 163; routes/user_routes.py:22
Description: `get_tasks` busca usuário e categoria por task. O relatório consulta as tasks de cada usuário em loop, `get_categories` conta tasks por categoria em loop e `get_users` usa `len(u.tasks)` com carga preguiçosa.
Impact: 1+2N consultas, e a latência cresce com os dados.
Recommendation: `joinedload` e agregações com GROUP BY (Playbook PB-10).

### [MEDIUM] F-09 — Validação frágil e inconsistente (AP-12)
File: routes/task_routes.py:113, 182, 261, 264; routes/report_routes.py:196-197; routes/user_routes.py:124-125
Description: `priority < 1` com valor não numérico levanta TypeError (500), `int(priority)` e `int(user_id)` na busca não têm tratamento, e `'name' in data` falha quando o corpo é nulo no PUT de categoria. O campo `active` do usuário não é validado, e o POST e o PUT de task validam regras diferentes.
Impact: 500 em entrada inválida e regras divergentes.
Recommendation: Validadores únicos reutilizados por POST e PUT (Playbook PB-07).

### [MEDIUM] F-10 — Tratamento de erro genérico e `except:` nu (AP-13)
File: routes/task_routes.py:62, 136, 151-154, 205, 221, 236; routes/user_routes.py:87-90, 130, 149; routes/report_routes.py:186, 207, 221
Description: `except:` sem tipo engole qualquer erro, e a resposta é sempre uma mensagem genérica repetida por handler. Não existe error handler central.
Impact: Erros reais ficam invisíveis e o tratamento é duplicado.
Recommendation: Exceções de domínio e error handler central com log (Playbook PB-11).

### [MEDIUM] F-11 — API deprecated: Model.query.get() (Deprecated)
File: routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213
Description: `Query.get()` é a API legada do SQLAlchemy 2.x.
Impact: Gera aviso de deprecação e sairá nas próximas versões.
Recommendation: `db.session.get(Model, id)` (Playbook PB-16).

### [MEDIUM] F-12 — API deprecated: datetime.utcnow() (Deprecated)
File: models/task.py:15, 16, 52; models/user.py:14; models/category.py:11; routes/task_routes.py:31, 72, 215, 285; routes/report_routes.py:35, 42, 45, 71, 133; routes/user_routes.py:172; services/notification_service.py:35; utils/helpers.py:38
Description: `datetime.utcnow()` é deprecated a partir do Python 3.12, inclusive como `default=` das colunas.
Impact: Aviso de deprecação e datetimes sem fuso.
Recommendation: `datetime.now(timezone.utc)` com cuidado na comparação com valores naive do banco (Playbook PB-16).

### [MEDIUM] F-13 — Código duplicado (AP-14)
File: routes/task_routes.py:17-28, 110, 177; routes/user_routes.py:61, 71, 106, 120, 162-169; routes/report_routes.py:15-22 vs routes/task_routes.py:275-279; utils/helpers.py:21
Description: Dict de task montado à mão em vez de `to_dict`, regex de e-mail em 3 lugares, listas de status e de roles repetidas em rotas, model e helpers, e a contagem por status repetida em `summary_report` e `task_stats`.
Impact: Mudança de regra exige edição em vários arquivos.
Recommendation: Constantes e validadores únicos (Playbook PB-12, PB-14).

### [MEDIUM] F-14 — Configuração de execução insegura (AP-16)
File: app.py:11, 15, 34
Description: `debug=True` com `host='0.0.0.0'`, CORS aberto e URI do banco fixa.
Impact: Console de debug acessível pela rede.
Recommendation: Debug, host e URI por config/env com defaults seguros (Playbook PB-01).

### [MEDIUM] F-15 — Rotas de categorias dentro de report_routes.py (OTHER)
File: routes/report_routes.py:157-223
Description: O CRUD de categorias está no arquivo de relatórios, e não existe `category_routes`. Os endpoints /categories são difíceis de localizar.
Impact: Organização que contradiz a separação por recurso.
Recommendation: Mover para `views/category_routes.py` e `controllers/category_controller.py` (Playbook PB-03).

### [LOW] F-16 — Magic numbers e strings mágicas (AP-17)
File: routes/task_routes.py:96, 99, 110, 113; routes/user_routes.py:64, 71; routes/report_routes.py:45, 180; models/task.py:39-48
Description: Limites de título (3/200), faixa de prioridade (1-5), tamanho mínimo de senha (4), janela de 7 dias, cor padrão `#000000` e status literais.
Impact: Regra de negócio escondida.
Recommendation: Constantes nomeadas em um módulo de config (Playbook PB-14).

### [LOW] F-17 — Imports e dependências não usados, print como logging (AP-19)
File: routes/task_routes.py:7, 149, 153, 219, 234; routes/user_routes.py:6, 83, 89, 147; routes/report_routes.py:7-8; app.py:7; utils/helpers.py:2-7, 31-41; models/task.py:3; requirements.txt:4-6
Description: Imports como `json, os, sys, time, hashlib` sem uso, funções `generate_id` e `log_action` nunca chamadas, `marshmallow`, `requests` e `python-dotenv` declarados e nunca importados, e `print` como log.
Impact: Ruído e dependências desnecessárias.
Recommendation: Remover o que não é usado e adotar `logging` (Playbook PB-15).

### [LOW] F-18 — Condicionais verbosas e comparação de tipo (AP-20)
File: models/task.py:38-60; models/user.py:34-38; routes/task_routes.py:141, 210; utils/helpers.py:103
Description: `is_overdue` com 4 níveis aninhados, `if x: return True else: return False` e `type(tags) == list`.
Impact: Legibilidade.
Recommendation: Expressões booleanas diretas e `isinstance` (Playbook PB-14).

================================
Total: 18 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]

---

# Segunda execução (2026-12-23)

Auditoria do código já refatorado, com a skill revisada (verificação de SQL/acesso a dados nos controllers e PB-18). Linhas referem-se ao código **antes** das correções desta execução (commit `9208c02`). O relatório acima é o da primeira execução e foi mantido como estava. O pedido desta revisão foi tratado como o `y` da Fase 2; não houve pausa separada.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask

## Summary
CRITICAL: 2 | HIGH: 1 | MEDIUM: 1 | LOW: 0
Deprecated APIs: none found

## Findings

### [CRITICAL] R-01 — Rotas de leitura sem autenticação (AP-05)
File: routes/user_routes.py:10, 15, 37; routes/report_routes.py:9, 14; routes/task_routes.py:10, 15, 20, 25; routes/category_routes.py:10
Description: A primeira execução protegeu apenas as escritas. `GET /users`, `/users/<id>` e `/users/<id>/tasks` seguiam públicas, assim como os relatórios, que devolvem nomes e e-mail.
Impact: Qualquer cliente lista contas, papéis e tarefas de qualquer pessoa.
Recommendation: Autorização também nas leituras, com checagem de dono (Playbook PB-18).

### [CRITICAL] R-02 — Default público para a chave de assinatura (AP-02)
File: config/settings.py:6
Description: `SECRET_KEY` cai em um valor literal versionado quando a variável não existe.
Impact: Com autenticação por token, quem lê o repositório assina um token de admin.
Recommendation: Sem `SECRET_KEY` no ambiente, gerar chave aleatória (Playbook PB-01).

### [HIGH] R-03 — Acesso a dados dentro dos controllers (AP-07)
File: controllers/category_controller.py:3, 11; controllers/report_controller.py:5, 26, 27, 53; controllers/task_controller.py:11, 15, 23, 31; controllers/user_controller.py:3, 17, 99
Description: Controllers importam `db` e chamam `db.session` e `Model.query` direto.
Impact: Controller acoplado ao ORM, contra a regra de dependência da própria skill.
Recommendation: Consultas e exclusões como métodos dos models (Playbook PB-03).

### [MEDIUM] R-04 — Escrita de tasks e categorias sem checagem de dono ou papel (AP-05)
File: routes/task_routes.py:30-45; routes/category_routes.py:15-30
Description: Qualquer usuário logado altera ou apaga task e categoria de qualquer um.
Impact: Um usuário comum mexe nos dados dos outros.
Recommendation: Definir a regra de posse de tasks e o papel que administra categorias (Playbook PB-18).


================================
Total: 4 findings
================================
```

## Resultado da Fase 3

R-01 a R-04 resolvidos. Após R-01 a R-03, 64 requisições antes e depois, sem nenhum 5xx; todas as diferenças são leituras que passaram a responder 401 ou 403. O R-04 foi corrigido em seguida, com a regra definida pelo responsável do projeto: task só é criada, alterada ou apagada pelo dono (`user_id`) ou por admin (task sem dono é restrita a admin, e o dono não a transfere), e categorias só são escritas por admin. No roteiro ampliado para 86 requisições, sem nenhum 5xx, as diferenças são as escritas agora negadas e os efeitos delas no estado do banco.

| Verificação | Resultado |
|---|---|
| A: import da conexão em controllers/routes/services | 0 (antes: 4) |
| B: SQL e acesso direto a dados em controllers/routes/services | 0 (antes: 9) |
| C: rotas sem token | só `/`, `/health`, `/login`, `POST /users` |

| Rota | Acesso |
|---|---|
| `GET /`, `GET /health` | público (status) |
| `POST /login`, `POST /users` | público (entrada e cadastro; `role` privilegiado exige admin) |
| `GET /tasks*`, `GET /categories` | logado |
| `POST /tasks`, `PUT/DELETE /tasks/<id>` | dono da task ou admin |
| `POST/PUT/DELETE /categories` | admin |
| `GET /users/<id>`, `/users/<id>/tasks`, `/reports/user/<id>` | dono ou admin |
| `PUT /users/<id>` | logado; o controller exige dono ou admin |
| `GET /users`, `GET /reports/summary`, `DELETE /users/<id>` | admin |

Limite conhecido: o papel vem do token, então mudança de `role` ou desativação só vale após novo login (o token expira em 8 h).
