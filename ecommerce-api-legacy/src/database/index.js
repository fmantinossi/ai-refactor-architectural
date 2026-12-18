// Conexão SQLite única do processo, encapsulada neste módulo, com API baseada em Promises.
const sqlite3 = require('sqlite3').verbose();
const config = require('../config');

const db = new sqlite3.Database(config.dbPath);

const run = (sql, params = []) => new Promise((resolve, reject) => {
  db.run(sql, params, function onRun(err) {
    if (err) return reject(err);
    return resolve({ lastID: this.lastID, changes: this.changes });
  });
});
const get = (sql, params = []) => new Promise((resolve, reject) => {
  db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
});
const all = (sql, params = []) => new Promise((resolve, reject) => {
  db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
});

// Serializa transações: a conexão é compartilhada, então BEGIN..COMMIT não pode intercalar.
let queue = Promise.resolve();
function runInTransaction(work) {
  const result = queue.then(async () => {
    await run('BEGIN');
    try {
      const value = await work({ run, get, all });
      await run('COMMIT');
      return value;
    } catch (err) {
      await run('ROLLBACK');
      throw err;
    }
  });
  queue = result.catch(() => {});
  return result;
}

async function initSchema(hashPassword) {
  await run('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)');
  await run('CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
  await run('CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)');
  await run('CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)');
  await run('CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');

  const { total } = await get('SELECT COUNT(*) AS total FROM courses');
  if (total > 0) return;
  await run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
    ['Leonan', 'leonan@fullcycle.com.br', await hashPassword('123')]);
  await run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
  await run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
  await run("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
}

module.exports = { run, get, all, runInTransaction, initSchema };
