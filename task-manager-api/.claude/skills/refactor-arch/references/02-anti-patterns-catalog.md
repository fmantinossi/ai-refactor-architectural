# 02 — Catálogo de Anti-Patterns (Fase 2)

Escala de severidade:

- **CRITICAL** — falha grave de segurança/arquitetura: expõe dados sensíveis, permite injeção, ou viola completamente a separação de responsabilidades.
- **HIGH** — forte violação de MVC/SOLID que dificulta manutenção e testes.
- **MEDIUM** — padronização, duplicação, performance moderada, validação ausente.
- **LOW** — legibilidade, nomenclatura, magic numbers.

Cada item: **ID — Nome (severidade)**, sinais de detecção concretos (greppáveis/observáveis), impacto e referência no playbook (`PB-xx`). Os exemplos de sintaxe são ilustrativos; aplique o conceito à stack detectada.

---

## CRITICAL

### AP-01 — SQL Injection (CRITICAL) → PB-02
**Sinais:** query montada por concatenação ou interpolação com dado externo: `"... WHERE id = " + str(id)`, `f"SELECT ... {x}"`, `` `SELECT ... ${x}` ``, `"... LIKE '%" + termo + "%'"`, `.format(` dentro de SQL. Endpoints que executam SQL recebido do cliente (`/admin/query`).
**Impacto:** leitura/alteração/destruição arbitrária de dados; bypass de login (`' OR '1'='1`).

### AP-02 — Credenciais e segredos hardcoded (CRITICAL) → PB-01
**Sinais:** `SECRET_KEY = "..."`, `password`/`pass`/`api_key`/`token`/`pk_live_` literais no código; usuário/senha de SMTP ou banco em classe/objeto de config no próprio código; segredos devolvidos em respostas (`/health` retornando `secret_key`).
**Impacto:** vazamento via repositório; segredos de produção versionados.

### AP-03 — God Class / God File (CRITICAL) → PB-03, PB-04
**Sinais:** um arquivo/classe acumula rotas + SQL + regra de negócio + validação + formatação para vários domínios (ex.: classe `AppManager` com `initDb`, rotas de checkout, relatório e delete; `models.py` com 300+ linhas cobrindo 4 entidades). Handler de rota com >40 linhas misturando I/O, negócio e persistência.
**Impacto:** impossível testar isoladamente; qualquer mudança afeta tudo.

### AP-04 — Armazenamento inseguro de senha (CRITICAL) → PB-08
**Sinais:** senha em texto puro (`senha TEXT` comparada com `=`); hash fraco/inadequado (`md5`, `sha1`, `base64`, hash caseiro tipo `badCrypto`); `password` incluído em respostas JSON (`to_dict` com senha); comparação de senha na própria query SQL.
**Impacto:** credenciais recuperáveis; tomada de contas.

### AP-05 — Endpoints administrativos/destrutivos sem autenticação (CRITICAL) → PB-01, PB-07
**Sinais:** rotas `/admin/reset-db`, `/admin/query`, `DELETE` de recursos sem verificação de identidade/papel; ausência total de middleware de auth; token falso (`'fake-jwt-token-' + id`). **Leitura também conta:** `GET` que devolve dados pessoais ou de negócio de usuários (`/users`, `/users/<id>`, `/users/<id>/tasks`, pedidos, relatórios) sem autenticação, ou autenticado mas sem checar o dono do recurso (IDOR: trocar o `id` na URL mostra os dados de outra pessoa).
**Como verificar:** liste **todas** as rotas, inclusive as `GET`, com o nível de acesso de cada uma (público, logado, dono-ou-admin, admin). Rota sem proteção e sem justificativa escrita para ser pública é ocorrência.
**Impacto:** qualquer cliente apaga/lê todo o banco.

---

## HIGH

### AP-06 — Lógica de negócio no Controller/Route handler (HIGH) → PB-04
**Sinais:** handler calcula totais/descontos/overdue, aplica regras de status, dispara notificações ou monta o payload manualmente; o mesmo bloco de regra (ex.: cálculo de "atrasada") repetido em vários handlers; regras de domínio em `routes/` ou em `controllers` com acesso direto ao banco.
**Impacto:** regra duplicada, não testável sem HTTP.

### AP-07 — Acesso a dados misturado com Controller/View (HIGH) → PB-03
**Sinais:** `get_db()`/`db.session`/`Model.query` dentro de handlers de rota; controller importando o módulo de banco; SQL fora de models/repositories. **SQL dentro de controller é ocorrência mesmo que a conexão chegue por injeção** (`tx.run('DELETE FROM ...')` não importa nada e continua sendo acesso a dados).
**Impacto:** acoplamento camada de apresentação ↔ persistência.

### AP-08 — Estado global mutável / acoplamento sem DI (HIGH) → PB-05
**Sinais:** `global db_connection`, singleton de conexão em variável de módulo, `globalCache = {}` mutável exportado, contadores globais (`totalRevenue`), serviços instanciados dentro de handlers/construtores (`new Database(':memory:')` no constructor), `check_same_thread=False` para contornar concorrência.
**Impacto:** estado compartilhado e race conditions; testes dependentes de ordem.

### AP-09 — Ausência de transação / fluxo multi-etapa não atômico (HIGH) → PB-06
**Sinais:** várias escritas dependentes (pedido + itens + estoque; matrícula + pagamento + auditoria) sem transação/rollback; erro no meio deixa dados inconsistentes; `commit` em cada passo; delete de entidade pai sem tratar filhos (matrículas/pagamentos órfãos).
**Impacto:** corrupção de dados, órfãos.

### AP-10 — Callback hell / controle de fluxo assíncrono manual (HIGH) → PB-09
**Sinais (JS):** callbacks aninhados > 3 níveis; contadores manuais (`pending--`, `if (pending === 0) res.json`) para sincronizar chamadas assíncronas; `res` enviado de dentro de aninhamento profundo; erro ignorado (`err` não tratado) em callbacks internos.
**Impacto:** respostas duplicadas/nunca enviadas, bugs de concorrência.

---

## MEDIUM

### AP-11 — Query N+1 (MEDIUM) → PB-10
**Sinais:** consulta dentro de loop `for`/`forEach` sobre resultado de outra consulta (`get_pedidos_usuario` com cursor2/cursor3 por item; `User.query.get(t.user_id)` por task; `Task.query.filter_by(user_id=u.id)` por usuário; `len(u.tasks)` em listagem; 3 níveis aninhados de `db.get`).
**Impacto:** 1+N (ou 1+N+M) queries; latência cresce com os dados.

### AP-12 — Validação ausente, inconsistente ou duplicada (MEDIUM) → PB-07
**Sinais:** `request.get_json()` sem checar `None` e sem tipo (`dados.get(...)` em body nulo → 500); `preco < 0` com `preco` string; `int(request.args[...])` sem try; validação repetida em POST e PUT com regras divergentes (POST valida tamanho do nome, PUT não); listas de valores válidos (`status`, `role`, categorias) duplicadas em vários arquivos.
**Impacto:** 500 em entrada inválida, regras divergentes.

### AP-13 — Tratamento de erros duplicado, genérico ou que vaza detalhes (MEDIUM) → PB-11
**Sinais:** `try/except Exception as e: return jsonify({"erro": str(e)}), 500` repetido em cada handler; `except:` ou `catch` vazio (bare except); erro de DB ignorado; `str(e)` exposto ao cliente; `res.status(500).send("Erro DB")` ad hoc.
**Impacto:** vazamento de internals; manutenção cara; erros engolidos.

### AP-14 — Código duplicado (MEDIUM) → PB-12
**Sinais:** serialização de linha→dict copiada em 4+ funções; mesmo bloco de overdue em 4 lugares; `get_pedidos_usuario` e `get_todos_pedidos` quase idênticos; regex de email em dois arquivos; `to_dict` ignorado e payload remontado à mão.
**Impacto:** correção precisa ser feita em N lugares.

### AP-15 — Efeitos colaterais/side effects embutidos (MEDIUM) → PB-13
**Sinais:** envio de e-mail/SMS/push, cache e logs de domínio simulados com `print` dentro do handler/model; `console.log` com dados sensíveis (número de cartão completo).
**Impacto:** acoplamento a infraestrutura, vazamento de dado sensível em log.

### AP-16 — Configuração de execução insegura (MEDIUM) → PB-01
**Sinais:** `debug=True`/`DEBUG=True` fixo; `host="0.0.0.0"` com debug; CORS aberto sem restrição (`CORS(app)`); `ambiente: "producao"` junto com debug.
**Impacto:** console de debug remoto (RCE no Werkzeug), exposição.

---

## LOW

### AP-17 — Magic numbers e strings mágicas (LOW) → PB-14
**Sinais:** limiares literais (`faturamento > 10000`, `0.1`, `len(nome) > 200`, `priority 1..5`, `len(password) < 4`), status/roles como strings soltas repetidas, `substring(0, 10)`, `10000` iterações.
**Impacto:** regra escondida, difícil ajustar.

### AP-18 — Nomenclatura ruim e variáveis de uma letra (LOW) → PB-14
**Sinais:** `u, e, p, cid, cc` para usuário/email/senha/curso/cartão; `cursor2/cursor3`; `p1..p5`; nomes abreviados no payload (`usr`, `eml`, `pwd`, `c_id`) — se fazem parte do contrato, mantenha no payload e renomeie internamente; funções que sombreiam builtins (`id`).
**Impacto:** legibilidade.

### AP-19 — Imports não usados, código morto, logging com print (LOW) → PB-15
**Sinais:** `import os, sys, json, math, hashlib, time` nunca usados; variáveis exportadas e não usadas (`totalRevenue`); `print`/`console.log` como logging; funções utilitárias nunca chamadas (`generate_id`, `format_date`); arquivos vazios (`routes/__init__.py` ok, mas `utils/__init__.py` vazio com helpers duplicados).
**Impacto:** ruído, confusão sobre o que é usado.

### AP-20 — Expressões condicionais verbosas (LOW) → PB-14
**Sinais:** `if x: return True else: return False`; `if ... : if ...: if ...:` aninhado onde uma expressão booleana basta (`is_overdue` com 4 níveis); `type(x) == list` em vez de `isinstance`.
**Impacto:** legibilidade.

---

## APIs DEPRECATED / obsoletas (checagem obrigatória)

Procure ativamente e reporte (severidade indicada) com o equivalente moderno:

| Sinal | Stack | Severidade | Substituto |
|---|---|---|---|
| `Model.query.get(id)` | SQLAlchemy 2.x (legacy Query API) | MEDIUM | `db.session.get(Model, id)` |
| `datetime.utcnow()` | Python ≥3.12 (deprecated) | MEDIUM | `datetime.now(timezone.utc)` |
| `datetime.utcnow` como `default=` de coluna | SQLAlchemy | MEDIUM | `default=lambda: datetime.now(timezone.utc)` |
| `@app.before_first_request` | Flask 2.3+ removido | HIGH | init na factory / `with app.app_context()` |
| `flask.json.JSONEncoder` | Flask 2.2+ deprecated | LOW | `app.json` provider |
| `app.run(debug=True)` em código final | Flask | ver AP-16 | `FLASK_DEBUG` via env |
| `hashlib.md5/sha1` para senha | Python | CRITICAL (ver AP-04) | `werkzeug.security.generate_password_hash` / `bcrypt` / `argon2` |
| `new Buffer(...)` | Node.js | MEDIUM | `Buffer.from(...)` |
| `var` | JavaScript | LOW | `const`/`let` |
| `callback-style` fs/db com aninhamento | Node.js | HIGH (ver AP-10) | `async/await` + `util.promisify` / API promise |
| `request` / `body-parser` separado | Node/Express ≥4.16 | LOW | `express.json()` |
| `res.send(status)` ou `res.status().send()` com texto para API JSON | Express | LOW | `res.status(n).json({...})` |
| `url.parse` | Node.js | LOW | `new URL()` |
| `os.popen`, `optparse`, `imp` | Python | LOW | `subprocess`, `argparse`, `importlib` |
| `typing.List/Dict` | Python ≥3.9 | LOW | `list[...]`/`dict[...]` |
| `sqlite3` sem context manager/`row_factory` manual | Python | LOW | `with sqlite3.connect(...)` |

Se nenhuma API deprecated for encontrada, declare explicitamente "Deprecated APIs: none found" no relatório.

---

## Anti-patterns de arquitetura em projetos parcialmente organizados

Ao auditar um projeto que já possui `models/routes/services/utils`, dê atenção extra a:
- Rotas com lógica/queries (AP-06, AP-07, AP-11) mesmo havendo pasta `services/` (service existente mas não usado pelas rotas → HIGH).
- `utils/` virando depósito de tudo (validação, regras, constantes, logging) → separar em validators/constants/services.
- Constantes definidas em `utils` e **ignoradas** (listas literais repetidas) → AP-14/AP-17.
- Config hardcoded em `app.py` e em services (`email_password`) → AP-02.
- Ausência de camada `controllers/` (rotas fazem o papel) → AP-06.
- Models anêmicos ou com regra misturada (`validate_status` no model e na rota) → AP-14.
