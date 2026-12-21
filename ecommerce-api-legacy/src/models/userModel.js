// Model recebe a conexão por injeção (não importa o módulo de database).
const createUserModel = (db) => ({
  findByEmail: (email) => db.get('SELECT id FROM users WHERE email = ?', [email]),
  // `executor` permite participar de uma transação aberta; por padrão usa a conexão injetada.
  create: async (name, email, passwordHash, executor = db) =>
    (await executor.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash])).lastID,
});

module.exports = { createUserModel };
