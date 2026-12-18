const { get, run } = require('../database');

const findByEmail = (email) => get('SELECT id FROM users WHERE email = ?', [email]);
const create = async (name, email, passwordHash, executor = { run }) =>
  (await executor.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash])).lastID;

module.exports = { findByEmail, create };
