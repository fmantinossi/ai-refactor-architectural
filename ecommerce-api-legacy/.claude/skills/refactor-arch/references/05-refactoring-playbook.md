# 05 — Playbook de Refatoração (Fase 3)

Transformações concretas, com antes/depois. Os exemplos usam Python/Flask e Node/Express; para outras stacks aplique o mesmo conceito com o idioma local. Preserve rotas, métodos, nomes de campos e status codes.

Ao validar, suba o servidor numa porta própria (`PORT=5055`) e encerre pelo PID guardado (`$!`): no macOS a porta 5000 é ocupada pelo AirPlay Receiver e o nome do processo vira `Python`, o que quebra `pkill -f python`.

Ordem recomendada: PB-01 → PB-02/05 → PB-03/04 → PB-07/11 → PB-18 → PB-09/10/12 → PB-13..15 → entry point.

---

## PB-01 — Extrair configuração e remover segredos (AP-02, AP-05, AP-16)

**Antes (Python)**
```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
app.run(host="0.0.0.0", port=5000, debug=True)
```
**Depois**
```python
# config/settings.py
import os
import secrets

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)  # nunca um default público: assina tokens
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DB_PATH = os.environ.get("DB_PATH", "loja.db")
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN")  # rotas admin exigem
```
**Antes (Node)**
```js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_123", port: 3000 };
```
**Depois**
```js
// src/config/index.js
module.exports = {
  port: Number(process.env.PORT || 3000),
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
  dbPath: process.env.DB_PATH || ':memory:',
};
```
Regras: nada de segredo literal; endpoints de debug (`/health`) não devolvem segredos; endpoints perigosos (`/admin/*`) exigem token vindo da config ou são removidos/desabilitados fora de debug. Documente as variáveis em `.env.example`.

---

## PB-02 — Queries parametrizadas (AP-01)

**Antes**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
```
**Depois**
```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))

# query dinâmica (busca): monte cláusulas fixas + lista de parâmetros
sql, params = "SELECT * FROM produtos WHERE 1=1", []
if termo:
    sql += " AND (nome LIKE ? OR descricao LIKE ?)"
    params += [f"%{termo}%"] * 2
if preco_min is not None:
    sql += " AND preco >= ?"; params.append(preco_min)
cursor.execute(sql, params)
```
Em ORM, use filtros (`Model.title.like(...)`) — nunca `text(f"...")`. Endpoints que executam SQL arbitrário do cliente (`/admin/query`) devem ser **removidos**.

---

## PB-03 — Separar acesso a dados em Models / quebrar God Class (AP-03, AP-07)

**Antes (God Class, Node)**
```js
class AppManager {            // db + schema + rotas + regra de checkout + relatório
  initDb() {...}
  setupRoutes(app) { app.post('/api/checkout', (req,res)=>{ /* SQL + regra + resposta */ }); ... }
}
```
**Depois**
```
src/
  database/index.js            // conexão + initSchema + seed
  models/{user,course,enrollment,payment,auditLog}Model.js   // SQL parametrizado
  controllers/{checkout,report,user}Controller.js
  routes/index.js              // app.post('/api/checkout', checkoutController.handle)
  app.js                       // composition root
```
Cada model expõe funções de dados (`findByEmail`, `create`, `listByCourse`) e não conhece `req/res`. Python análogo: `models.py` (314 linhas, 4 domínios) → `models/produto_model.py`, `usuario_model.py`, `pedido_model.py`, `relatorio_model.py`.

---

## PB-04 — Mover lógica de negócio da rota para o Controller/Service (AP-06)

**Antes (rota Flask com regra)**
```python
@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    for t in Task.query.all():
        if t.due_date and t.due_date < datetime.utcnow() and t.status not in ('done','cancelled'):
            task_data['overdue'] = True
        ...
```
**Depois**
```python
# models/task.py
def is_overdue(self): ...                 # regra intrínseca (uma só vez)

# controllers/task_controller.py
def list_tasks():
    tasks = Task.list_with_relations()    # 1 query com join
    return [t.to_dict(include_overdue=True) for t in tasks]

# views/task_routes.py
@task_bp.get('/tasks')
def get_tasks():
    return jsonify(task_controller.list_tasks()), 200
```
A rota só traduz HTTP; o controller decide; o model sabe seus dados. Cálculos como desconto por faixa de faturamento vão para o controller/service com constantes nomeadas (PB-14).

---

## PB-05 — Eliminar estado global e injetar dependências (AP-08)

**Antes**
```python
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection
```
**Depois**
```python
# database/connection.py
def get_db():
    if "db" not in g:                      # uma conexão por request (Flask g)
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db: db.close()

# app.py (composition root)
def create_app():
    app = Flask(__name__); app.config.from_object(Settings)
    app.teardown_appcontext(close_db)
    ...
```
**Node (obrigatório, as duas metades):** (1) a conexão vive só no módulo `database` (um objeto com `run/get/all/runInTransaction`); (2) models e controllers **não** dão `require('../database')`: são factories que recebem a conexão e o composition root (`app.js`) é o único que importa `database` e injeta.
```js
// models/userModel.js  — sem require('../database')
const createUserModel = (db) => ({
  findByEmail: (email) => db.get('SELECT id FROM users WHERE email = ?', [email]),
  create: async (name, email, hash, executor = db) =>
    (await executor.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, hash])).lastID,
});
module.exports = { createUserModel };

// controllers/checkoutController.js
const createCheckoutController = ({ db, models, services }) => ({ checkout: async (req, res) => { /* ... */ } });

// app.js (composition root): db = require('./database'); models = { user: createUserModel(db), ... }
```
Cache/estado vira um módulo com interface (`cache.set/get`) sem exportar o objeto mutável cru. **Verificação:** `grep -rn "require('../database')" src/models src/controllers src/services` deve retornar vazio.

---

## PB-06 — Transações em fluxos multi-etapa (AP-09)

**Antes**
```python
cursor.execute("INSERT INTO pedidos ...")
for item in itens:
    cursor.execute("INSERT INTO itens_pedido ...")
    cursor.execute("UPDATE produtos SET estoque = estoque - ...")
db.commit()           # erro no meio = estado parcial
```
**Depois**
```python
try:
    db.execute("BEGIN")
    pedido_id = pedido_model.create(db, usuario_id, total)
    for item in itens:
        pedido_model.add_item(db, pedido_id, item)
        produto_model.decrement_stock(db, item["produto_id"], item["quantidade"])
    db.commit()
except Exception:
    db.rollback(); raise
```
**Node (sqlite3):** `db.serialize(() => { db.run('BEGIN'); ...; db.run('COMMIT') })` com `ROLLBACK` no erro, ou encapsule em helper `runInTransaction(async tx => {...})`. Em delete de pai, remova/trate filhos na mesma transação, **com o SQL no model**: o controller só chama o método.

**Antes (SQL no controller)**
```js
const deleteUser = async (req, res) => {
  await db.runInTransaction(async (tx) => {
    await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
    await tx.run('DELETE FROM users WHERE id = ?', [id]);
  });
};
```
**Depois**
```js
// models/userModel.js
deleteWithDependents: (id) => db.runInTransaction(async (tx) => {
  await tx.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
  await tx.run('DELETE FROM users WHERE id = ?', [id]);
}),
// controllers/userController.js
await models.user.deleteWithDependents(Number(req.params.id));
```

---

## PB-07 — Validação centralizada (AP-12)

**Antes** — validação repetida e divergente em POST/PUT; `request.get_json()` sem checar `None`.
**Depois**
```python
# utils/validators.py (ou constants + validators)
VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")

def validate_task_payload(data, partial=False):
    if not isinstance(data, dict): raise ValidationError("Dados inválidos")
    if "title" in data and not (MIN_TITLE <= len(data["title"].strip()) <= MAX_TITLE):
        raise ValidationError("Título deve ter entre 3 e 200 caracteres")
    if "status" in data and data["status"] not in VALID_STATUSES:
        raise ValidationError("Status inválido")
    return data
```
Uma função por entidade usada por POST **e** PUT (`partial` diferencia). Constantes de listas válidas ficam em um só lugar. Mantenha as mensagens e status 400 originais. Rotas admin: decorator/middleware `require_admin` lendo token da config.

---

## PB-08 — Hash seguro de senha e não expor senha (AP-04)

**Antes**
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
'password': self.password   # em to_dict()
cursor.execute("... WHERE email = '"+email+"' AND senha = '"+senha+"'")
```
**Depois**
```python
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, pwd): self.password = generate_password_hash(pwd)
def check_password(self, pwd): return check_password_hash(self.password, pwd)

def to_dict(self):                      # sem password
    return {"id": self.id, "name": self.name, "email": self.email, ...}
```
Portabilidade: `generate_password_hash` usa `scrypt` por padrão, que não existe em alguns Pythons (ex.: macOS/LibreSSL → `AttributeError: hashlib.scrypt`); passe `method="pbkdf2:sha256"` explicitamente.
Login: buscar por e-mail (parametrizado) e verificar o hash em código. Dados de seed devem ser inseridos já com hash. Node: `crypto.scrypt`/`bcrypt` no lugar de `badCrypto`. **Mudança de contrato declarada:** campo `senha`/`password` deixa de aparecer nas respostas.

---

## PB-09 — Callbacks → async/await (AP-10, deprecated callback style)

**Antes**
```js
this.db.all("SELECT * FROM courses", [], (err, courses) => {
  let pending = courses.length;
  courses.forEach(c => this.db.all("...", [c.id], (err, enrs) => { ...; pending--; if (pending===0) res.json(report); }));
});
```
**Depois**
```js
// database/index.js — promisify uma vez
const all = (sql, p=[]) => new Promise((ok, ko) => db.all(sql, p, (e, r) => e ? ko(e) : ok(r)));

// controllers/reportController.js
exports.financialReport = async (req, res, next) => {
  try { res.json(await reportService.build()); } catch (e) { next(e); }
};
```
`reportService.build()` usa **uma** query com JOIN (PB-10) e `Promise.all` quando houver chamadas independentes. Nunca controle fluxo com contadores manuais.

---

## PB-10 — Eliminar N+1 (AP-11)

**Antes**
```python
for row in pedidos:
    itens = cursor.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in itens:
        prod = cursor.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```
**Depois**
```python
rows = db.execute("""
  SELECT p.id pid, p.usuario_id, p.status, p.total, p.criado_em,
         i.produto_id, i.quantidade, i.preco_unitario, pr.nome produto_nome
  FROM pedidos p
  LEFT JOIN itens_pedido i ON i.pedido_id = p.id
  LEFT JOIN produtos pr ON pr.id = i.produto_id
""").fetchall()
# agrupar por pid em um dict -> lista de pedidos com itens
```
ORM: `joinedload`/`selectinload` (`Task.query.options(joinedload(Task.user), joinedload(Task.category))`), contagens com `GROUP BY` em vez de `count()` por registro. Preserve o texto "Desconhecido" para produto ausente (use `COALESCE`).

---

## PB-11 — Tratamento de erros centralizado (AP-13)

**Antes** — `try/except Exception as e: return jsonify({"erro": str(e)}), 500` em cada handler; `except:` vazio.
**Depois**
```python
# utils/errors.py
class AppError(Exception):
    status = 500
class NotFoundError(AppError): status = 404
class ValidationError(AppError): status = 400

# middlewares/error_handler.py
def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(e): return jsonify({"erro": str(e), "sucesso": False}), e.status

    @app.errorhandler(Exception)
    def _unexpected(e):
        app.logger.exception("unhandled")           # detalhe só no log
        return jsonify({"erro": "Erro interno do servidor"}), 500
```
**Express:** `app.use((err, req, res, next) => { logger.error(err); res.status(err.status || 500).json({ error: err.expose ? err.message : 'Erro interno' }); })` registrado **depois** das rotas; controllers async chamam `next(err)`. Controllers lançam `NotFoundError`/`ValidationError` em vez de montar a resposta de erro.

---

## PB-12 — Remover duplicação (AP-14)

**Antes** — dict montado à mão em 4 funções; bloco de overdue em 4 rotas; `get_pedidos_usuario` ≈ `get_todos_pedidos`.
**Depois**
```python
def _row_to_produto(row): return {k: row[k] for k in ("id","nome","descricao","preco","estoque","categoria","ativo","criado_em")}

def get_pedidos(db, usuario_id=None):        # uma função, filtro opcional
    sql = BASE_PEDIDOS_SQL + (" WHERE p.usuario_id = ?" if usuario_id else "")
    ...
```
No ORM, reutilize `Model.to_dict()` e `Model.is_overdue()` em todas as rotas; regex de email e listas de valores válidos ficam num único módulo.

---

## PB-13 — Isolar efeitos colaterais em serviço (AP-15)

**Antes**
```python
print("ENVIANDO EMAIL: Pedido " + str(id) + " criado ...")
print("ENVIANDO SMS: ...")
```
```js
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```
**Depois**
```python
# services/notification_service.py
class NotificationService:
    def order_created(self, pedido_id, usuario_id):
        logger.info("order_created pedido=%s usuario=%s", pedido_id, usuario_id)
# controller recebe o service (injeção) e chama notification.order_created(...)
```
Logs nunca incluem número de cartão completo nem chaves (`****4444`). Gateway de pagamento vira `paymentService.charge(card, amount)` isolado.

---

## PB-14 — Constantes nomeadas, nomes claros, expressões simples (AP-17, AP-18, AP-20)

**Antes**
```python
if faturamento > 10000: desconto = faturamento * 0.1
elif faturamento > 5000: desconto = faturamento * 0.05
def is_admin(self):
    if self.role == 'admin': return True
    else: return False
```
```js
let u = req.body.usr; let e = req.body.eml; let cid = req.body.c_id;
```
**Depois**
```python
DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))   # config/constants

def calcular_desconto(faturamento):
    return next((faturamento * rate for limit, rate in DISCOUNT_TIERS if faturamento > limit), 0)

def is_admin(self): return self.role == "admin"
```
```js
const { usr: userName, eml: email, pwd: password, c_id: courseId, card } = req.body; // payload mantido, nomes internos claros
```

---

## PB-15 — Logging, imports e código morto (AP-19)

**Antes**
```python
import os, sys, json, datetime, hashlib      # não usados
print(f"Task criada: {task.id}")
```
**Depois**
```python
import logging
logger = logging.getLogger(__name__)
logger.info("task created id=%s", task.id)
```
Remova imports/exports/funções nunca usados (verifique com grep antes). Node: `console.log` → módulo `logger` simples (ou `console` encapsulado) com níveis.

---

## PB-16 — Substituir APIs deprecated (catálogo, seção Deprecated)

| Antes | Depois |
|---|---|
| `Task.query.get(id)` | `db.session.get(Task, id)` |
| `datetime.utcnow()` | `datetime.now(timezone.utc)` |
| `default=datetime.utcnow` | `default=lambda: datetime.now(timezone.utc)` |
| `new Buffer(x)` | `Buffer.from(x)` |
| `var x` | `const x` / `let x` |
| callbacks aninhados | `async/await` (PB-09) |

Cuidado: `datetime.now(timezone.utc)` produz datetime *aware*; ao comparar com valores *naive* do banco, normalize (`.replace(tzinfo=None)`) para não quebrar comparações existentes.

---

## PB-17 — Entry point / Composition Root

**Depois (Flask)**
```python
# app.py
def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)
    CORS(app, origins=Settings.CORS_ORIGINS)
    init_db(app)
    register_routes(app)                 # views/*.py -> Blueprints
    register_error_handlers(app)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
```
**Depois (Express)**
```js
// src/app.js
const app = express();
app.use(express.json());
app.use('/api', routes);
app.use(errorHandler);
module.exports = app;
// src/server.js (ou bloco final de app.js): app.listen(config.port)
```
Mantenha o comando de start original funcionando (`python app.py`, `npm start`).

---

## PB-18 — Proteger rotas, inclusive as de leitura (AP-05)

Proteger só `POST`/`PUT`/`DELETE` deixa os dados expostos: quem lê não precisa escrever para causar dano. Parta de **negar por padrão** e classifique cada rota:

| Nível | Quando usar | Sem token | Usuário sem direito |
|---|---|---|---|
| público | cadastro, login, health, catálogo aberto (justifique) | 200 | 200 |
| logado | dados compartilhados entre os usuários do sistema | 401 | não se aplica |
| dono-ou-admin | dados de **um** usuário (perfil, tarefas, pedidos, relatório individual) | 401 | 403 |
| admin | listagens de usuários, relatórios agregados, operações destrutivas | 401 | 403 |

**Antes (Flask)**
```python
@user_bp.get('/users')                      # qualquer um lista e-mails e papéis
def get_users(): return respond(ctrl.list_users())

@user_bp.get('/users/<int:user_id>')        # trocar o id mostra outra pessoa
def get_user(user_id): return respond(ctrl.get_user(user_id))
```
**Depois**
```python
# middlewares/auth.py
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user = _authenticate()            # 401 se token ausente/inválido
        return view(*args, **kwargs)
    return wrapper

def self_or_admin_required(param="user_id"):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if g.current_user["role"] != ADMIN_ROLE and g.current_user["id"] != kwargs[param]:
                raise ForbiddenError("Acesso negado")   # antes do 404: não revela quais ids existem
            return view(*args, **kwargs)
        return wrapper
    return decorator

# routes/user_routes.py
@user_bp.get('/users')
@admin_required
def get_users(): return respond(ctrl.list_users())

@user_bp.get('/users/<int:user_id>')
@self_or_admin_required()
def get_user(user_id): return respond(ctrl.get_user(user_id))
```
**Antes (Express)**
```js
router.get('/users', wrap(userController.list));
router.get('/users/:id', wrap(userController.get));
```
**Depois**
```js
// middlewares/auth.js
const selfOrAdmin = (param = 'id') => (req, res, next) => {
  if (req.user.role === 'admin' || req.user.id === Number(req.params[param])) return next();
  return next(new ForbiddenError('Acesso negado'));
};
// routes
router.get('/users', requireAuth, requireAdmin, wrap(userController.list));
router.get('/users/:id', requireAuth, selfOrAdmin(), wrap(userController.get));
```
Se o projeto não tem autenticação de usuário, crie token assinado no login (`itsdangerous`, JWT) antes de proteger. Se não tem login nenhum, proteja com token administrativo vindo da config. Proteger uma leitura **muda o contrato**: liste a rota em `Behavior Changes`.
