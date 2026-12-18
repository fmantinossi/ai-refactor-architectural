# Skill `refactor-arch` — Refatoração Arquitetural Automatizada

Skill do **Claude Code** que analisa, audita e refatora um backend para o padrão **MVC**, independente de linguagem/framework. Validada em 3 projetos legados: `code-smells-project` (Python/Flask), `ecommerce-api-legacy` (Node.js/Express) e `task-manager-api` (Python/Flask parcialmente em camadas).

- Skill: `.claude/skills/refactor-arch/` (dentro de cada um dos 3 projetos)
- Relatórios de auditoria: `reports/audit-project-{1,2,3}.md`
- Enunciado original do desafio: ver histórico do git (`README.md` do commit inicial)

---

## A) Análise Manual

Análise feita lendo o código dos 3 projetos antes de escrever a skill. Linhas referem-se ao código **original** (pré-refatoração).

### Projeto 1 — `code-smells-project` (Python/Flask, API de E-commerce)

Arquitetura: 4 arquivos (`app.py`, `controllers.py`, `models.py`, `database.py`, ~780 linhas). Há uma separação de nomes, mas sem camadas reais: `models.py` mistura SQL, regra de negócio e formatação; `controllers.py` acessa o banco e dispara notificações.

| # | Sev. | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | **SQL Injection** por concatenação em quase todas as queries, inclusive login | `models.py:28,48-49,58-60,68,92,110,127-128,140,150,174,280,291-297` | Bypass de login (`' OR '1'='1`), leitura/destruição de dados |
| 2 | CRITICAL | **Endpoints admin sem autenticação**: `/admin/reset-db` apaga o banco e `/admin/query` executa SQL arbitrário do cliente | `app.py:56-84` | Qualquer cliente destrói/lê tudo |
| 3 | CRITICAL | **Segredos hardcoded e vazados**: `SECRET_KEY` fixa, e `/health` devolve `secret_key` e `db_path` | `app.py:7`, `controllers.py:285-289` | Credencial exposta no repo e na API |
| 4 | CRITICAL | **Senhas em texto puro** (coluna `senha`, comparada na query, retornada em `GET /usuarios`) | `database.py:31`, `models.py:83,99,110` | Credenciais recuperáveis |
| 5 | HIGH | **Estado global mutável**: conexão única em variável de módulo com `check_same_thread=False` | `database.py:4-8` | Race conditions, impossível testar |
| 6 | HIGH | **Regra de negócio fora do lugar**: criação de pedido (estoque/total) no model; desconto por faixa no model; notificações (`print` de e-mail/SMS/push) no controller | `models.py:133-169,256-262`, `controllers.py:208-210,247-250` | Camadas misturadas; não testável |
| 7 | HIGH | **Pedido sem transação**: pedido, itens e baixa de estoque com um commit no fim, e erro no meio deixa estado parcial | `models.py:133-169` | Inconsistência de estoque |
| 8 | MEDIUM | **N+1**: pedidos → itens → produto, com 3 níveis de cursor | `models.py:171-201,203-233` | 1+N+M queries |
| 9 | MEDIUM | **Validação inconsistente**: o PUT de produto não valida tamanho do nome nem categoria (o POST valida); `get_json()` nulo vira 500 em `login`/`status` | `controllers.py:24-62` vs `64-96`, `169-171,239-240` | Dado inválido entra pelo PUT |
| 10 | MEDIUM | **Tratamento de erro duplicado** que vaza `str(e)` em ~15 handlers | `controllers.py` (todo) | Vazamento de internals, repetição |
| 11 | MEDIUM | **Config insegura**: `debug=True` + `host=0.0.0.0` + `"ambiente": "producao"` | `app.py:8,88`, `controllers.py:286-288` | Console de debug exposto |
| 12 | LOW | **Código duplicado**: dict de produto montado 3×, de pedido 2× | `models.py:12-21,31-40,304-313`, `178-199` vs `211-232` | Correção em N lugares |
| 13 | LOW | **Magic numbers/strings**: faixas 10000/5000/1000 e taxas, lista de categorias, status | `models.py:257-262`, `controllers.py:52,242` | Regra escondida |
| 14 | LOW | **`print` como logging**; parâmetro `id` sombreia o builtin | `controllers.py:8,57,106,179`, `models.py:24,54,65` | Legibilidade |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS com checkout)

Arquitetura: 3 arquivos (`app.js`, `AppManager.js`, `utils.js`, ~180 linhas). `AppManager` é uma God Class: banco + schema + seed + rotas + regra de checkout + relatório.

| # | Sev. | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | **Credenciais hardcoded** (`dbPass`, `paymentGatewayKey` `pk_live_...`, SMTP) | `utils.js:1-7` | Chave de produção versionada |
| 2 | CRITICAL | **God Class `AppManager`** (DB + schema + 3 rotas + regra de negócio) | `AppManager.js:4-139` | Sem separação de responsabilidades |
| 3 | CRITICAL | **Cripto caseira (`badCrypto`)**, que codifica em base64 e trunca em 10 chars (não é hash), e o log imprime o **cartão completo** e a chave do gateway | `utils.js:17-23`, `AppManager.js:68,45` | Senhas triviais de reverter e dado de cartão em log |
| 4 | HIGH | **Callback hell** com contadores manuais (`coursesPending--`/`enrPending--`) para sincronizar o relatório | `AppManager.js:37-77,83-128` | Resposta nunca enviada se erro/lista vazia (`enrollments` não checa `err`) |
| 5 | HIGH | **Fluxo de checkout sem transação** (matrícula, pagamento e auditoria em inserts independentes) | `AppManager.js:50-63` | Matrícula sem pagamento em caso de falha |
| 6 | HIGH | **DELETE de usuário deixa matrículas/pagamentos órfãos** (a própria resposta admite) | `AppManager.js:131-137` | Integridade referencial |
| 7 | HIGH | **Estado global mutável** (`globalCache`, `totalRevenue` exportados) e banco criado no constructor | `utils.js:9-10,12-15`, `AppManager.js:7` | Acoplamento sem DI |
| 8 | MEDIUM | **N+1 em 3 níveis** (cursos → matrículas → usuário → pagamento) | `AppManager.js:83-128` | Queries multiplicadas |
| 9 | MEDIUM | **Erros ad hoc** (`res.status(500).send("Erro DB")`), erro de auditoria ignorado, validação mínima (sem formato de e-mail/cartão) | `AppManager.js:35,41,57` | Falhas silenciosas |
| 10 | LOW | **Nomes de 1 letra** (`u,e,p,cid,cc`) | `AppManager.js:29-33` | Legibilidade |
| 11 | LOW | **Magic string** de regra de pagamento (`cc.startsWith("4")`) e `totalRevenue` nunca usado | `AppManager.js:46`, `utils.js:10` | Regra escondida, código morto |
| 12 | LOW | **Respostas de erro em texto puro** em API JSON; `let` em vez de `const` | `AppManager.js` (todo) | Inconsistência de contrato |

### Projeto 3 — `task-manager-api` (Python/Flask, Task Manager, parcialmente em camadas)

Arquitetura: já tem `models/`, `routes/`, `services/`, `utils/`, mas sem controllers: as rotas fazem tudo. `services/` e `utils/helpers.py` existem **sem uso**.

| # | Sev. | Problema | Onde | Por que importa |
|---|---|---|---|---|
| 1 | CRITICAL | **Senha com MD5** e `password` incluído em `to_dict()` (vaza em `/users` e `/login`) | `models/user.py:21,29,32` | Hash quebrável e hash exposto na API |
| 2 | CRITICAL | **Segredos hardcoded**: `SECRET_KEY` e senha SMTP | `app.py:13`, `services/notification_service.py:7-10` | Credenciais versionadas |
| 3 | CRITICAL | **Autenticação falsa** (`'fake-jwt-token-'+id`) e nenhuma rota protegida (inclusive `DELETE /users`) | `routes/user_routes.py:207-211` | Sem controle de acesso |
| 4 | HIGH | **Lógica de negócio nas rotas** (sem camada de controllers): overdue calculado 6× em lugares diferentes | `routes/task_routes.py:30-39,71-80,284-287`, `report_routes.py:33-43,132-135`, `user_routes.py:171-180` | Regra duplicada; `Task.is_overdue()` existe e é ignorado |
| 5 | HIGH | **Camadas existentes ignoradas**: `process_task_data`, `NotificationService` e as constantes de `helpers.py` nunca são usados; rotas repetem a validação | `utils/helpers.py:57-116`, `services/notification_service.py` | Código morto e validação divergente |
| 6 | MEDIUM | **N+1**: `User.query.get`/`Category.query.get` por task; stats por usuário; `len(u.tasks)` na listagem | `task_routes.py:41-57`, `report_routes.py:55-56`, `user_routes.py:22` | 1+2N queries |
| 7 | MEDIUM | **APIs deprecated**: `Model.query.get()` (SQLAlchemy 2.x), `datetime.utcnow()` (Python 3.12+) | `task_routes.py:42,67,117`, `models/task.py:15,52`, vários | Será removido |
| 8 | MEDIUM | **Validação frágil**: `priority < 1` com tipo não numérico gera 500; `int(priority)`/`int(user_id)` sem try; `except:` nu engole erro | `task_routes.py:113,182,261,264,62,136` | 500 em entrada inválida |
| 9 | MEDIUM | **Routes de categorias dentro de `report_routes.py`** e `debug=True` em `0.0.0.0` | `report_routes.py:157-223`, `app.py:34` | Organização e exposição |
| 10 | LOW | **Imports não usados** (`json, os, sys, time, hashlib`) | `task_routes.py:7`, `app.py:7`, `utils/helpers.py:2-7`, `user_routes.py:5-6` | Ruído |
| 11 | LOW | **Magic numbers/strings**: limites de título/prioridade, listas de status/roles repetidas, `len(password) < 4` | `task_routes.py:96-114`, `user_routes.py:64,71`, `models/task.py:39` | Regra espalhada |
| 12 | LOW | **Condicionais verbosas** (`is_overdue` com 4 níveis, `if x: True else False`) e `type(x) == list` | `models/task.py:50-60`, `models/user.py:34-38`, `task_routes.py:141` | Legibilidade |

---

## B) Construção da Skill

### Estrutura

```
.claude/skills/refactor-arch/
├── SKILL.md                              # prompt: 3 fases + regras + formato de saída
└── references/
    ├── 01-project-analysis.md            # Fase 1: detecção de stack/banco/domínio/arquitetura
    ├── 02-anti-patterns-catalog.md       # Fase 2: 20 anti-patterns + tabela de APIs deprecated
    ├── 03-report-template.md             # Fase 2: formato do relatório
    ├── 04-mvc-guidelines.md              # Fase 3: estrutura alvo e responsabilidades
    └── 05-refactoring-playbook.md        # Fase 3: 17 transformações antes/depois
```

### Decisões de design

- **SKILL.md é o "orquestrador"**: define as 3 fases, o formato exato das saídas e as travas de segurança. O conhecimento de domínio fica nas referências, lidas **sob demanda** (a fase carrega só o arquivo de que precisa).
- **Pausa obrigatória na Fase 2**: o SKILL.md proíbe modificar arquivos antes do `y` do usuário.
- **Contrato de comportamento (baseline)** no início da Fase 3: antes de mexer em código, a skill sobe a app original, captura a resposta de cada endpoint e depois compara. Isso torna a validação "endpoints continuam respondendo" mensurável, não opinativa.
- **Evidência, não estimativa**: linhas verificadas com `cat -n`; contagem de arquivos/linhas com `wc -l`.
- **Catálogo com sinais greppáveis**: cada anti-pattern tem "Sinais" concretos (ex.: `"... WHERE id = " + str(id)`), e não descrições vagas, e aponta para o `PB-xx` correspondente do playbook. O ID liga detecção → correção.

### Anti-patterns do catálogo e por quê

20 itens distribuídos: **5 CRITICAL** (SQL injection, segredos, God Class, senha insegura, endpoints admin abertos), **5 HIGH** (lógica de negócio em controller, acesso a dados misturado, estado global/sem DI, falta de transação, callback hell), **6 MEDIUM** (N+1, validação, erro duplicado, duplicação, side effects embutidos, config insegura), **4 LOW** (magic numbers, nomes, imports/logging, condicionais verbosas). Foram derivados dos problemas encontrados na análise manual dos 3 projetos e generalizados (por exemplo, "callback hell" cobre o Node e "God Class" cobre Python e Node). Há ainda uma seção de **APIs deprecated** (tabela sinal → stack → substituto) e uma seção específica para **projetos parcialmente organizados**.

### Como garanti que é agnóstica de tecnologia

- Os conceitos (config, model, controller, view/route, error handler, composition root) são descritos sem depender de linguagem; os nomes de pastas vêm da stack detectada na Fase 1.
- O catálogo traz sinais em várias sintaxes (`+`, f-string, template literal) e as transformações do playbook trazem exemplos Python **e** Node.
- A Fase 1 detecta stack por heurística (manifesto + imports), sem lista fixa de projetos.
- A Fase 3 diferencia monólito de projeto parcialmente organizado: no segundo, mantém `models/` e `routes/`, adiciona `controllers/` e **não reescreve do zero**.
- A skill é copiável: não referencia nenhum arquivo ou nome específico dos projetos.

### Desafios

- **Projeto parcialmente organizado**: a skill precisava achar problemas sem a "bagunça" óbvia. Resolvi com a seção do catálogo sobre camadas existentes ignoradas (service/util sem uso, constante ignorada).
- **Refatorar sem quebrar o contrato**: corrigir segurança muda payloads (ex.: remover `senha` da resposta). Resolvi com a seção `Behavior Changes` na saída da Fase 3, que torna explícitas as mudanças intencionais.
- **Datetime aware vs naive** ao trocar `utcnow()`: o playbook (PB-16) alerta para normalizar na comparação.

---

## C) Resultados

> Seção preenchida após a execução da skill nos 3 projetos (relatórios em `reports/`, logs de boot/endpoints e checklists). **Pendente.**

---

## D) Como Executar

### Pré-requisitos
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado
- Python 3.9+ (projetos 1 e 3) e Node.js 18+ (projeto 2)

### Comandos

```bash
# Projeto 1
cd code-smells-project
pip install -r requirements.txt
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
npm install
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
pip install -r requirements.txt
claude "/refactor-arch"
```

A skill imprime a Fase 1, depois o relatório da Fase 2 e **pergunta `[y/n]`**; só após `y` ela modifica arquivos (Fase 3).

### Como validar a refatoração

```bash
# Python (projetos 1 e 3)
python app.py &              # deve subir sem erro (porta 5000)
curl -s localhost:5000/health

# Node (projeto 2)
npm start &                  # porta 3000
curl -s -X POST localhost:3000/api/checkout -H 'Content-Type: application/json' \
  -d '{"usr":"Ana","eml":"ana@x.com","pwd":"abc","c_id":2,"card":"4111222233334444"}'
curl -s localhost:3000/api/admin/financial-report
```
O arquivo `api.http` (projeto 2) e as rotas em cada `README.md` de projeto listam os endpoints para conferir.
